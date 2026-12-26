"""Compares every live Salesforce record with the exam data, field by field."""
import json, sys
from crm import load
c = load()
def rows(p): return json.load(open(p))["records"]
def cmp(obj, cols, live):
    want = {r[0]: r[1:] for r in c.execute(f"SELECT {','.join(cols)} FROM {obj}").fetchall()}
    n = lambda v: None if v in (None, "") else (float(v) if isinstance(v,(int,float)) else str(v))
    have = {r[0]: r[1:] for r in live}
    bad = [(k,cols[i+1],w,h) for k in want.keys()&have.keys() for i,(w,h) in enumerate(zip(want[k],have[k])) if (n(w) if cols[i+1]!="Email" else str(w).lower())!=(n(h) if cols[i+1]!="Email" else str(h).lower())]
    print(obj,"exam",len(want),"live",len(live),"missing",len(want.keys()-have.keys()),"extra",len(have.keys()-want.keys()),"different fields",len(bad),bad[:5])
o,l,a = map(rows, sys.argv[1:4])
oc="PT_ID__c Account_PT_ID Name Type StageName Amount CloseDate Last_Buyer_Contact__c Contract_End_Date__c".split()
cmp("Opportunity",oc,[[(r["Account"] or {}).get("PT_ID__c") if k=="Account_PT_ID" else r.get(k) for k in oc] for r in o])
lc="PT_ID__c FirstName LastName Email Company LeadSource Status Demo_Requested_On__c First_Human_Reply__c".split()
cmp("Lead",lc,[[r.get(k) for k in lc] for r in l])
ac="PT_ID__c Name Website BillingCity BillingCountry NumberOfEmployees".split()
cmp("Account",ac,[[r.get(k) for k in ac] for r in a])
