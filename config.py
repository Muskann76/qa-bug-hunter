"""Central test configuration."""
import os

BASE_URL = "https://www.saucedemo.com"
DEFAULT_TIMEOUT = 10
PASSWORD = "secret_sauce"

# SauceDemo ships special users that behave differently ON PURPOSE,
# so testers can practise finding real defects.
STANDARD = "standard_user"
PROBLEM = "problem_user"
ERROR = "error_user"
PERFORMANCE = "performance_glitch_user"
VISUAL = "visual_user"

LOGIN_SLA_SECONDS = 2.0   # a login should finish within this time

HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
BROWSER = os.getenv("BROWSER", "chrome").lower()  # chrome | firefox
