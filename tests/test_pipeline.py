"""Contract, edge-case and reconciliation tests (standard-library unittest)."""
import csv
import tempfile
import unittest
from pathlib import Path
from src.generate_demo import SCHEMAS, generate
from src.pipeline import build, snapshot, run, DataQualityError, METRICS

START, CUTOFF = "2026-12-21", "2027-01-18"
USERS = [("u1","2026-12-21","Organic","Wallet"),
         ("u2","2026-12-21","Paid","Wallet"),
         ("u3","2027-01-11","Referral","Payments"),
         ("u4","2027-01-18","Paid","Wallet")]
KYC = [("u1","2026-12-21"),("u2","2027-01-04"),("u3","2027-01-11"),("u4","2027-01-18")]
TX = [("t1","u1","2026-12-21","success",10000),
      ("t2","u1","2027-01-03","success",25000),
      ("t3","u1","2027-01-04","failed",50000),
      ("t4","u1","2027-01-18","success",100000),
      ("t5","u2","2027-01-04","success",20000),
      ("t6","u3","2027-01-11","success",10000),
      ("t7","u4","2027-01-18","success",10000)]


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.write()

    def tearDown(self):
        self.temp.cleanup()

    def write(self, users=USERS, kyc=KYC, transactions=TX):
        for name, rows in zip(SCHEMAS, [users,kyc,transactions]):
            with (self.root / f"{name}.csv").open("w",newline="",encoding="utf-8") as f:
                writer=csv.writer(f);writer.writerow(SCHEMAS[name]);writer.writerows(rows)

    def data(self):
        c,q=build(self.root,START,CUTOFF)
        try:return snapshot(c,q,"synthetic demo")
        finally:c.close()

    def assert_bad(self):
        with self.assertRaises(DataQualityError):self.data()

    def test_counts_and_funnel(self):
        p=self.data()
        totals={k:sum(r[k] for r in p["segment_kpis"]) for k in METRICS}
        self.assertEqual(totals, dict(signups=3,eligible14=2,kyc14=1,activated14=1,successful_txns=4,failed_txns=1,volume_paise=65000))

    def test_exclusive_cutoff(self):
        p=self.data()
        self.assertEqual(sum(r["signups"] for r in p["segment_kpis"]),3)
        self.assertEqual(sum(r["volume_paise"] for r in p["segment_kpis"]),65000)

    def test_exact_day14_excluded(self):
        r=next(r for r in self.data()["segment_kpis"] if r["channel"]=="Paid")
        self.assertEqual((r["eligible14"],r["kyc14"],r["activated14"]),(1,0,0))

    def test_day13_included(self):
        self.write(kyc=[("u1","2027-01-03")],transactions=[("t2","u1","2027-01-03","success",100)])
        r=next(r for r in self.data()["segment_kpis"] if r["channel"]=="Organic")
        self.assertEqual((r["kyc14"],r["activated14"]),(1,1))

    def test_recent_signup_excluded_funnel(self):
        r=next(r for r in self.data()["segment_kpis"] if r["channel"]=="Referral")
        self.assertEqual((r["eligible14"],r["activated14"],r["successful_txns"]),(0,0,1))

    def test_retention_maturity(self):
        recent=[r for r in self.data()["retention"] if r["channel"]=="Referral"]
        self.assertEqual([(r["week"],r["eligible"],r["active"]) for r in recent],[(0,1,1)])

    def test_retention_failed_not_active(self):
        org=[r for r in self.data()["retention"] if r["channel"]=="Organic"]
        self.assertEqual({r["week"]:r["active"] for r in org},{0:1,1:1,2:0,3:0})

    def test_zero_activity_user(self):
        self.write(users=[USERS[0]],kyc=[],transactions=[])
        rows=self.data()["segment_kpis"]
        self.assertEqual(rows[0]["eligible14"],1)
        self.assertEqual(rows[0]["activated14"],0)
        self.assertEqual(rows[0]["volume_paise"],0)

    def test_empty_inputs(self):
        self.write([],[],[])
        p=self.data()
        self.assertEqual(p["segment_kpis"],[])
        self.assertEqual(p["retention"],[])

    def test_duplicate_user(self):
        self.write(users=USERS+[USERS[0]])
        self.assert_bad()

    def test_duplicate_kyc(self):
        self.write(kyc=KYC+[KYC[0]])
        self.assert_bad()

    def test_duplicate_transaction(self):
        self.write(transactions=TX+[TX[0]])
        self.assert_bad()

    def test_orphan_transaction(self):
        self.write(transactions=[("x","ghost","2026-12-21","success",100)])
        self.assert_bad()

    def test_invalid_amount(self):
        for amount in (0,-1,"1.5","NaN"):
            with self.subTest(amount=amount):
                self.write(transactions=[("x","u1","2026-12-21","success",amount)])
                self.assert_bad()

    def test_invalid_status(self):
        self.write(transactions=[("x","u1","2026-12-21","refunded",100)])
        self.assert_bad()

    def test_invalid_date(self):
        self.write(users=[("u1","2026-02-30","Organic","Wallet")])
        self.assert_bad()

    def test_invalid_header(self):
        (self.root/"users.csv").write_text("wrong,columns\n1,2\n")
        self.assert_bad()

    def test_kyc_before_signup(self):
        self.write(kyc=[("u1","2026-12-20")],transactions=[])
        self.assert_bad()

    def test_failed_tx_before_signup(self):
        self.write(transactions=[("x","u1","2026-12-20","failed",100)])
        self.assert_bad()

    def test_success_before_kyc(self):
        self.write(transactions=[("x","u2","2026-12-21","success",100)])
        self.assert_bad()

    def test_success_without_kyc(self):
        self.write(kyc=[],transactions=[TX[0]])
        self.assert_bad()

    def test_invalid_window(self):
        with self.assertRaises(DataQualityError):build(self.root,CUTOFF,START)

    def test_export_reconciles_and_is_repeatable(self):
        a=run(self.root,self.root/"out",self.root/"dash",START,CUTOFF,"synthetic demo")
        before=(self.root/"dash/data.js").read_bytes()
        b=run(self.root,self.root/"out",self.root/"dash",START,CUTOFF,"synthetic demo")
        self.assertEqual(a,b)
        self.assertEqual(before,(self.root/"dash/data.js").read_bytes())
        with (self.root/"out/segment_kpis.csv").open() as f:
            self.assertEqual(sum(int(r["signups"]) for r in csv.DictReader(f)),3)

    def test_synthetic_generator_repeatable(self):
        generate(self.root/"one",40,106)
        generate(self.root/"two",40,106)
        for name in SCHEMAS:
            self.assertEqual((self.root/"one"/f"{name}.csv").read_bytes(),(self.root/"two"/f"{name}.csv").read_bytes())

    def test_exact_maturity_boundary(self):
        self.write(users=[("u1","2027-01-04","Organic","Wallet")],kyc=[],transactions=[])
        r=self.data()["segment_kpis"][0]
        self.assertEqual(r["eligible14"],1)
        self.assertEqual(len(self.data()["retention"]),2)


if __name__=="__main__":
    unittest.main()
