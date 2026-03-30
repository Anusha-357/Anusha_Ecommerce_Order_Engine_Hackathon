# Simple toggle-based failure simulation engine
# In a real app we might store this in Redis or DB

class FailureEngineSettings:
    force_payment_failure = False

def toggle_payment_failure(status=None):
    if status is not None:
        FailureEngineSettings.force_payment_failure = status
    else:
        FailureEngineSettings.force_payment_failure = not FailureEngineSettings.force_payment_failure
    return FailureEngineSettings.force_payment_failure

def is_payment_failure_forced():
    return FailureEngineSettings.force_payment_failure
