# Load the service before any test imports OpenCV, as in production: app.main sets the
# image size limit, and OpenCV reads it only once, when it is loaded.
import app.main  # noqa: F401
