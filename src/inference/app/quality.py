"""Photo quality check (FR-4, reduced for the MVP: resolution and blur)."""
import cv2

MIN_SIDE = 320
# Variance of the Laplacian on a copy whose longer side is 640 px. On 34 photos of dataset A
# the score was 30 or more, and 3.3 or less after artificial blur. Provisional value: it still
# has to be checked on 50 good and 50 unusable photos (docs/06, FR-4).
MIN_BLUR_SCORE = 10.0
REFERENCE_SIDE = 640


def blur_score(image):
    """Higher is sharper. The common size makes scores of different cameras comparable."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    scale = REFERENCE_SIDE / max(gray.shape)
    if scale < 1:
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_AREA)
    return float(cv2.Laplacian(gray, cv2.CV_64F).var())


def check(image):
    height, width = image.shape[:2]
    score = blur_score(image)
    reason = None
    if min(height, width) < MIN_SIDE:
        reason = "low_resolution"
    elif score < MIN_BLUR_SCORE:
        reason = "blurry"
    return {"ok": reason is None, "reason": reason, "blur_score": round(score, 1),
            "width": width, "height": height}
