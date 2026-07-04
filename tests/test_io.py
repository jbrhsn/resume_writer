import os

from resume_writer.io import read_file, write_output


def test_read_file_round_trip(tmp_path):
    p = tmp_path / "in.md"
    p.write_text("hello world")
    assert read_file(str(p)) == "hello world"


def test_write_output_creates_missing_dirs(tmp_path):
    target = tmp_path / "outputs" / "nested" / "resume.md"
    assert not target.parent.exists()
    write_output(str(target), "content")
    assert target.read_text() == "content"
    assert os.path.isdir(target.parent)


def test_write_output_plain_filename(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    write_output("out.md", "x")
    assert (tmp_path / "out.md").read_text() == "x"
