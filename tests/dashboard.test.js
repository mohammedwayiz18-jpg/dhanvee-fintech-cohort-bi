const test=require('node:test'), assert=require('node:assert/strict');
const {aggregate,pct,filter,group,retentionCells,csv}=require('../dashboard/app');
const rows=[
 {cohort_week:'2026-12-21',channel:'Organic',product:'Wallet',signups:10,eligible14:8,kyc14:6,activated14:4,successful_txns:5,failed_txns:1,volume_paise:500},
 {cohort_week:'2026-12-28',channel:'Paid',product:'Payments',signups:20,eligible14:10,kyc14:8,activated14:3,successful_txns:4,failed_txns:2,volume_paise:400}
];
test('aggregation uses weighted denominator',()=>{let a=aggregate(rows);assert.equal(a.signups,30);assert.equal(pct(a.activated14,a.eligible14),'38.9%')});
test('empty filters use all rows',()=>assert.equal(filter(rows,{channel:''}).length,2));
test('combined filters intersect',()=>assert.deepEqual(filter(rows,{product:'Wallet',channel:'Paid'}),[]));
test('empty denominators and zero volume',()=>{assert.equal(pct(0,0),'—');assert.equal(aggregate([]).volume_paise,0)});
test('cohorts grouped by chronological date',()=>assert.equal(group(rows.reverse(),'cohort_week')[0][0],'2026-12-21'));
test('retention ratios aggregate counts, not percentages',()=>{let r=retentionCells([{cohort_week:'a',week:1,eligible:10,active:2},{cohort_week:'a',week:1,eligible:2,active:2}]);assert.deepEqual(r.get('a|1'),{eligible:12,active:4})});
test('CSV quotes and guards formula injection',()=>{let content=csv([{...rows[0],channel:'=1+1',product:'a"b'}]);assert.ok(content.includes('"'+"'"+'=1+1"'));assert.ok(content.includes('"a""b"'))});
