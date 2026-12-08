from config import CORROBORATION_BONUS, MAX_CORROBORATION_BONUS, CONFLICT_PENALTY


def compute_confidence(reliability, n_corroborations, conflicted):
    """
    confidence = source reliability + corroboration bonus - conflict penalty

    Evidence-based part: n_corroborations (counted from real stored sources).
    Heuristic part: the reliability numbers and the bonus/penalty sizes (our assumptions).
    """
    bonus = min(n_corroborations * CORROBORATION_BONUS, MAX_CORROBORATION_BONUS)
    penalty = CONFLICT_PENALTY if conflicted else 0.0
    return round(max(0.05, min(0.99, reliability + bonus - penalty)), 2)