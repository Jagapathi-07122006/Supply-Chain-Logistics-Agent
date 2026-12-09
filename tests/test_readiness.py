from verification.readiness_audit import audit

def test_readiness_audit_passes_for_complete_tree():
    result=audit(); assert result["status"]=="PASSED", result["issues"]
