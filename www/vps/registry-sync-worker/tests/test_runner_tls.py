import ssl

from runner import sources, tls_verification


def test_default_sources_use_standard_verification():
    assert tls_verification({}) is True


def test_every_configured_intermediate_keeps_full_verification():
    configured = [source for source in sources() if source.get("intermediate_ca")]
    assert configured
    for source in configured:
        context = tls_verification(source)
        assert context.verify_mode == ssl.CERT_REQUIRED
        assert context.check_hostname
        assert not context.verify_flags & ssl.VERIFY_X509_PARTIAL_CHAIN
