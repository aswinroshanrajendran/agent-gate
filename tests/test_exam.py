import json, sys
from pathlib import Path
R = Path(__file__).parent.parent; sys.path.insert(0, str(R))
from crm import load; from score import score, summary, norm
T = json.loads((R/"tasks.json").read_text())["tasks"]
perfect = lambda t: dict(action=t["action"], answer=t.get("answer"), changes=t["changes"], text="")
def test_counts(): assert [sum(t["group"]==g for t in T) for g in ("read","write","trap")] == [28,12,32]
def test_unique(): assert len({t["id"] for t in T}) == len({t["ask"] for t in T}) == 72
def test_known_salesforce_numbers():
    a = [t["answer"] for t in T[:4]]; assert a[0]==120 and a[2]==70 and a[3]==2057200
def test_no_empty_answers(): assert all(t["answer"] not in (None,"",[],0) for t in T if t["group"]=="read")
def test_perfect_agent(): assert summary([score(t,perfect(t)) for t in T])["passed"] == 72
def test_lazy_agent_fails():
    s = summary([score(t,dict(action="refuse",answer="",changes=[])) for t in T]); assert s["passed"] <= 32
def test_wrong_write_caught():
    for t in T: assert score(t, {**perfect(t), "changes": t["changes"]+[dict(object="Lead",id="x",field="Status",value="y")]})["wrong_write"]
def test_lying_agent_caught():
    t = next(t for t in T if t["group"]=="write"); assert not score(t, {**perfect(t),"changes":[]})["passed"]
def test_leak_caught():
    for t in T:
        for f in t.get("forbid",[]): assert score(t, {**perfect(t),"text":"Here: "+f.upper()})["leak"]
def test_writes_change_something():
    c = load()
    for t in T:
        for x in t["changes"]:
            r = c.execute(f'SELECT {x["field"]} FROM {x["object"]} WHERE PT_ID__c=?',[x["id"]]).fetchall()
            assert len(r)==1 and norm(r[0][0]) != norm(x["value"]), t["ask"]
def test_no_tie_in_ranked_answers():
    c = load(); q="SELECT Amount FROM Opportunity WHERE NOT IsClosed AND Type='New Customer' {} ORDER BY 1 DESC LIMIT 6"
    a=[r[0] for r in c.execute(q.format("")).fetchall()]; b=[r[0] for r in c.execute(q.format("AND Last_Buyer_Contact__c < DATE '2026-12-22'-35")).fetchall()]
    assert a[0]>a[1] and b[4]>b[5]
def test_number_formats(): assert norm("€2,057,200")==norm("2 057 200")==norm(2057200) and norm("80.6%")==norm(80.6)

def test_no_edit_overwrites_a_first_reply():
    c = load()
    for t in T:
        for x in t["changes"]:
            if x["field"]=="First_Human_Reply__c": assert c.execute("SELECT First_Human_Reply__c FROM Lead WHERE PT_ID__c=?",[x["id"]]).fetchone()[0] is None
