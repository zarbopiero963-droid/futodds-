from dataclasses import replace
from live_recovery_gate import Proof, RecoveryGate

def test_transport_does_not_authorize_assessment_and_partial_proof(tmp_path):
    p=tmp_path/'recovery.sqlite'
    g=RecoveryGate(p,20,{"score":["score"],"momentum":["score","timeline"]})
    k="archived-match"
    assert g.evaluate(k,0)["state"]=="feed_unavailable"
    gen=g.connection(k,"connected",1)
    assert g.evaluate(k,1)["state"]=="verification_pending"
    proof=Proof(k,gen,4,1,"f"*64,True,True,("score",))
    assert not g.verify(k,replace(proof,time_consistent=False),4)
    assert not g.verify(k,replace(proof,reconciled=False),4)
    assert g.verify(k,proof,4)
    assert g.evaluate(k,4)["components"]=={"score":"enabled","momentum":"awaiting_inputs"}
    assert g.evaluate(k,25)["state"]=="stale"
    assert g.evaluate(k,25)["last_verified_at_ms"]==4

def test_repeated_outages_restart_and_revision(tmp_path):
    p=tmp_path/'recovery.sqlite'
    spec={"score":["score"]}
    g=RecoveryGate(p,50,spec)
    k="archive"
    gen=g.connection(k,"connected",10)
    proof=Proof(k,gen,11,1,"a"*64,True,True,("score",))
    assert g.verify(k,proof,11)
    assert g.connection(k,"disconnected",12) > gen
    assert g.connection(k,"connected",11)>gen  # out-of-order heartbeat
    assert g.evaluate(k,14)["components"]["score"]=="suspended"
    g.db.close()
    g=RecoveryGate(p,50,spec)
    assert g.evaluate(k,15)["last_verified_at_ms"]==11
    g.connection(k,"reconnecting",15)
    g.connection(k,"disconnected",16)
    g.connection(k,"reconnecting",17)
    newer=g.connection(k,"connected",18)
    assert newer>gen and not g.verify(k,proof,18)
    fresh=replace(proof,generation=newer,observed_at_ms=19)
    assert g.verify(k,fresh,19)
    assert g.invalidate(k,newer,2,20,"source_correction")
    assert not g.verify(k,fresh,20)
    assert g.evaluate(k,20)["state"]=="verification_pending"
    assert g.verify(k,replace(fresh,revision=3,observed_at_ms=21),21)
    assert g.evaluate(k,21)["components"]["score"]=="enabled"
    assert g.db.execute("select count(*) from timeline").fetchone()[0]==10

def test_does_not_accept_future_or_cross_fixture_proof(tmp_path):
    g=RecoveryGate(tmp_path/'gate',10,{'score':['score']})
    a=g.connection("a","connected",4)
    proof=Proof("a",a,6,1,"b"*64,True,True,("score",))
    assert not g.verify("a",proof,5)
    assert g.connection("b","connected",4)==a
    assert not g.verify("b",proof,7)
    assert g.verify("a",proof,7)
    assert g.evaluate("a",6)["state"]=="verification_pending"


def test_supervised_startup_requires_new_proof(tmp_path):
    p=tmp_path/'recovery.sqlite'
    g=RecoveryGate(p,50,{'score':['score']})
    n=g.connection("a","connected",1)
    proof=Proof("a",n,2,1,"b"*64,True,True,("score",))
    assert g.verify("a",proof,2)
    g.db.close()
    g=RecoveryGate(p,50,{'score':['score']})
    g.process_restart(3)
    assert g.evaluate("a",3)["state"]=="process_restart"
    assert not g.verify("a",proof,4)
    assert g.evaluate("a",4)["last_verified_at_ms"]==2
    g.connection("a","reconnecting",5)
    n=g.connection("a","connected",6)
    assert g.evaluate("a",6)["state"]=="verification_pending"
    assert g.verify("a",replace(proof,generation=n,observed_at_ms=7),7)
