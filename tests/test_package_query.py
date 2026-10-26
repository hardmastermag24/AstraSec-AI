import io
import pytest
from tools.collect_crypto import installed_package_rows, installed_packages


def test_inventory_filters_installed_crypto_packages_without_named_missing_packages():
    text='openssl\t3.0\tinstalled\nlibssl3\t\tnot-installed\nlibssl3t64:amd64\t3.0\tinstalled\nother\t1\tinstalled\n'
    assert installed_package_rows(text)==['openssl\t3.0\tinstalled','libssl3t64:amd64\t3.0\tinstalled']


def test_empty_installed_matches_does_not_invent_package_presence():
    assert installed_package_rows('liboqs0\t\tnot-installed\n')==[]


@pytest.mark.parametrize('status,truncated',[(1,False),(0,True),(-2,False)])
def test_package_query_errors_and_truncation_remain_failures(monkeypatch,status,truncated):
    import tools.collect_crypto as collector
    monkeypatch.setattr(collector,'capture_command',lambda args:(b'diagnostic',status,truncated))
    class Output:
        buffer=io.BytesIO()
        def write(self,value):pass
    monkeypatch.setattr(collector.sys,'stdout',Output())
    assert installed_packages()==1
