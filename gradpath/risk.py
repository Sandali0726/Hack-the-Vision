"""PERSON A: dropout-risk model."""
from gradpath.contracts import RiskResult, StudentInput


def train() -> dict:
    """Train on load_students(), save to MODEL_FILE and return test metrics.

    See docs/TASKS.md, tasks A1 to A5.
    """
    raise NotImplementedError("Person A: train the risk model")


def predict_risk(student: StudentInput) -> RiskResult:
    """Load the saved model, then return the risk and its strongest factors."""
    raise NotImplementedError("Person A: predict and explain the risk")


if __name__ == "__main__":
    print(train())
