from src.context_loader import choose_context

def test_context_contract():
    assert choose_context("context budget", 100)["budget"] == 100
