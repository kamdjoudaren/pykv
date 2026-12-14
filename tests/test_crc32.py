import pytest

from pykv.record import (
    encoder_enregistrement,
    verifier_checksum
)


def test_checksum_valide():
    enregistrement = encoder_enregistrement("BTC", "95000")

    record = enregistrement[:-4]
    checksum_bytes = enregistrement[-4:]

    verifier_checksum(record, checksum_bytes)

def test_checksum_corrompu():
    enregistrement = encoder_enregistrement("BTC", "95000")

    record = enregistrement[:-4]
    checksum_bytes = enregistrement[-4:]

    record_corrompu = record.replace(b"95000", b"15000")


    with pytest.raises(ValueError):
        verifier_checksum(record_corrompu, checksum_bytes)


