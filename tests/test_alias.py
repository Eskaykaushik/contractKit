import contractkit
import contractKit


def test_lowercase_alias_exports_public_api():
    assert contractkit.__version__ == contractKit.__version__ == "0.3.0"
    assert contractkit.extract_clauses is contractKit.extract_clauses
    assert contractkit.summarize_contract is contractKit.summarize_contract
    assert contractkit.read_pdf is contractKit.read_pdf
    assert contractkit.split_into_clauses is contractKit.split_into_clauses
    assert contractkit.Clause is contractKit.Clause
    assert contractkit.Contract is contractKit.Contract
    assert contractkit.ContractClient is contractKit.ContractClient
    assert contractkit.create_provider is contractKit.create_provider
    assert contractkit.chunk_text is contractKit.chunk_text


def test_star_import_works_from_lowercase_package():
    from contractkit import (  # noqa: F401
        Clause,
        ContractClient,
        ContractKitError,
        create_provider,
        summarize_contract_async,
    )


def test_provider_registry_shared():
    assert contractkit.PROVIDERS is contractKit.PROVIDERS
