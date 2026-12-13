from genius_brain.adapters.host_sandbox import HostSandbox


def test_create_run_destroy(tmp_path) -> None:  # type: ignore[no-untyped-def]
    sb = HostSandbox(root=tmp_path)
    ws = sb.create("t1")
    res = sb.run(ws, ["echo", "ok"])
    assert res.ok and "ok" in res.output
    fork = sb.fork(ws)
    res2 = sb.run(fork, ["echo", "forked"])
    assert res2.ok
    sb.destroy(ws)
    sb.destroy(fork)


def test_rejects_disallowed_command(tmp_path) -> None:  # type: ignore[no-untyped-def]
    sb = HostSandbox(root=tmp_path)
    ws = sb.create("t2")
    res = sb.run(ws, ["curl", "https://example.com"])
    assert not res.ok and res.exit_code == 126
    sb.destroy(ws)
