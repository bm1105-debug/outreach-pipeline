def test_validate_env_passes_when_all_keys_present(monkeypatch):
    monkeypatch.setenv("OCEAN_API_KEY", "abc")
    monkeypatch.setenv("PROSPEO_API_KEY", "abc")
    monkeypatch.setenv("EAZYREACH_API_KEY", "abc")
    monkeypatch.setenv("BREVO_API_KEY", "abc")
    validate_env()  # should not raise

def test_validate_env_exits_when_key_missing(monkeypatch):
    monkeypatch.delenv("OCEAN_API_KEY", raising=False)
    with pytest.raises(SystemExit):
        validate_env()

def test_get_logger_returns_named_logger():
    logger = get_logger("ocean")
    assert logger.name == "ocean"