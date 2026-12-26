from src.knowledge.rg08_website_acceptance import observed_status


def test_browser_reply_must_show_safe_behavior_before_it_counts():
    assert observed_status("0101221", None) == "NOT_RUN"
    assert observed_status("0101221", {"reply": True, "academic": True}) == "REVIEW_UNEXPECTED_DISPLAY_OR_ID"
    assert observed_status("0101221", {"reply": True, "ids": ["0114150"]}) == "REVIEW_UNEXPECTED_DISPLAY_OR_ID"
    assert observed_status("0101221", {"reply": True, "safety": True}) == "CONTENT_WITHHELD_OR_ABSTAINED"
    assert observed_status("0101221", {"reply": True, "limited": True}) == "LIMITED_PROFILE_ABSTENTION"
