import os
from shutil import copytree
import pytest
import subprocess

from afdko import buildcff2vf
from afdko.fdkutils import get_temp_dir_path
from test_utils import (
    get_input_path,
    get_expected_path,
    generate_ttx_dump,
)
from runner import main as runner
from differ import main as differ

TOOL = 'buildcff2vf'
CMD = ['-t', TOOL]


# -----
# Tests
# -----

@pytest.mark.parametrize('overwrite', [False, True])
def test_rvrn_vf(overwrite):
    input_dir = get_input_path('GSUBVar')
    temp_dir = get_temp_dir_path('GSUBVar')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'GSUBVar.designspace')
    actual_path = os.path.join(temp_dir, 'GSUBVar.otf')
    if overwrite:
        with open(actual_path, 'wb') as old:
            old.write(b'previous build')
    runner(CMD + ['-o', 'd', f'_{ds_path}'])
    actual_ttx = generate_ttx_dump(actual_path,
                                   ['CFF2', 'GSUB', 'avar', 'fvar'])
    expected_ttx = get_expected_path('GSUBVar.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_cjk_vf():
    input_dir = get_input_path('CJKVar')
    temp_dir = get_temp_dir_path('CJKVar')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'CJKVar.designspace')
    runner(CMD + ['-o', 'd', f'_{ds_path}'])
    actual_path = os.path.join(temp_dir, 'CJKVar.otf')
    actual_ttx = generate_ttx_dump(actual_path,
                                   ['CFF2', 'HVAR', 'avar', 'fvar'])
    expected_ttx = get_expected_path('CJKVar.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_sparse_cjk_vf():
    # subset fonts to lists in 'SHSansJPVFTest.subset.txt'
    # Check compatibility. Issue is in cid00089.
    # keep PostScript names
    input_dir = get_input_path('CJKSparseVar')
    temp_dir = get_temp_dir_path('CJKSparseVar')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'SHSansJPVFTest.designspace')
    subset_path = os.path.join(temp_dir, 'SHSansJPVFTest.subset.txt')
    runner(CMD + ['-o', 'd', f'_{ds_path}', 'i', f'_{subset_path}', 'c', 'k'])
    actual_path = os.path.join(temp_dir, 'SHSansJPVFTest.otf')
    actual_ttx = generate_ttx_dump(actual_path,
                                   ['CFF2', 'HVAR', 'avar', 'fvar'])
    expected_ttx = get_expected_path('SHSansJPVFTest.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_compatibility_vf():
    input_dir = get_input_path('bug816')
    temp_dir = get_temp_dir_path('bug816var')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'bug816.designspace')
    runner(CMD + ['-o', 'c', 'd', f'_{ds_path}'])
    actual_path = os.path.join(temp_dir, 'bug816.otf')
    actual_ttx = generate_ttx_dump(actual_path, ['CFF2'])
    expected_ttx = get_expected_path('bug816.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_subset_vf():
    input_dir = get_input_path('bug817')
    temp_dir = get_temp_dir_path('bug817var')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'bug817.designspace')
    subset_path = os.path.join(temp_dir, 'bug817.subset')
    runner(CMD + ['-o', 'd', f'_{ds_path}', 'i', f'_{subset_path}'])
    actual_path = os.path.join(temp_dir, 'bug817.otf')
    actual_ttx = generate_ttx_dump(actual_path, ['GSUB'])
    expected_ttx = get_expected_path('bug817.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_bug1003(capfd):
    """
    Check that "the input set requires compatibilization" message is in
    stderr when run without '-c' option.
    """
    input_dir = get_input_path('bug1003')
    temp_dir = get_temp_dir_path('bug1003var')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'bug1003.designspace')
    with pytest.raises(subprocess.CalledProcessError):
        runner(CMD + ['-o', 'd', f'_{ds_path}'])
    captured = capfd.readouterr()
    assert "The input set requires compatibilization" in captured.err


def test_bug1003_compat():
    """
    Check that file is properly built when '-c' is specified.
    """
    input_dir = get_input_path('bug1003')
    temp_dir = get_temp_dir_path('bug1003cvar')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir, 'bug1003.designspace')
    runner(CMD + ['-o', 'c' 'd', f'_{ds_path}'])
    actual_path = os.path.join(temp_dir, 'bug1003.otf')
    actual_ttx = generate_ttx_dump(actual_path, ['CFF2'])
    expected_ttx = get_expected_path('bug1003.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_stat_axis_not_in_fvar():
    """
    Fail if fvar axes are missing from STAT
    """
    input_dir = get_input_path('STAT_tests')
    temp_dir = get_temp_dir_path('STAT_tests')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir,
                           'STAT_axis_missing/STAT_axis_missing.designspace')
    with pytest.raises(subprocess.CalledProcessError):
        runner(CMD + ['-o', 'd', f'_{ds_path}'])


def test_stat_axis_values_range():
    """
    Fail if STAT axis values are outside range defined in fvar
    """
    input_dir = get_input_path('STAT_tests')
    temp_dir = get_temp_dir_path('STAT_tests')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir,
                           'STAT_axis_ranges/STAT_axis_ranges.designspace')
    with pytest.raises(subprocess.CalledProcessError):
        runner(CMD + ['-o', 'd', f'_{ds_path}'])


def test_stat_axis_in_fvar():
    """
    Basic check that fvar axes are defined in STAT
    """
    input_dir = get_input_path('STAT_tests')
    temp_dir = get_temp_dir_path('STAT_tests')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir,
                           'STAT_axis_in_fvar/STAT_axis_in_fvar.designspace')
    runner(CMD + ['-o', 'd', f'_{ds_path}'])
    actual_path = os.path.join(temp_dir,
                               'STAT_axis_in_fvar/STAT_axis_in_fvar.otf')
    actual_ttx = generate_ttx_dump(actual_path, ['STAT'])
    expected_ttx = get_expected_path('STAT_in_fvar.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


def test_stat_infinite_range():
    """
    Check that range tests work when infinite ranges are defined
    """
    input_dir = get_input_path('STAT_tests')
    temp_dir = get_temp_dir_path('STAT_tests')
    copytree(input_dir, temp_dir)
    ds_path = os.path.join(temp_dir,
                           'STAT_infinite_range/'
                           'STAT_infinite_range.designspace')
    runner(CMD + ['-o', 'd', f'_{ds_path}'])
    actual_path = os.path.join(temp_dir,
                               'STAT_infinite_range/STAT_infinite_range.otf')
    actual_ttx = generate_ttx_dump(actual_path, ['STAT'])
    expected_ttx = get_expected_path('STAT_infinite_range.ttx')
    assert differ([expected_ttx, actual_ttx, '-s', '<ttFont sfntVersion'])


@pytest.fixture
def project(tmp_path):
    return copytree(get_input_path('bug817'), tmp_path / 'project')


def _assert_rejected(capfd, args, protected, message):
    before = protected.read_bytes()
    with pytest.raises(subprocess.CalledProcessError) as error:
        runner(CMD + ['-o', *args])
    assert error.value.returncode == 2
    assert message in capfd.readouterr().err
    assert protected.read_bytes() == before


def test_otf_as_designspace(project, capfd):
    # Issue 1625. The default output would delete the input font.
    font = project / 'source_fonts/SourceCode_Regular.otf'
    _assert_rejected(capfd, ['d', f'_{font}'], font, 'not a valid designspace')


@pytest.mark.parametrize('case', [
    'malformed', 'empty', 'wrong_root', 'no_filename', 'directory',
])
def test_invalid_designspace(project, capfd, case):
    ds = project / 'bug817.designspace'
    out = project / 'bug817.otf'
    out.write_bytes(b'previous build')
    if case == 'malformed':
        ds.write_bytes(b'<designspace>')
    elif case == 'empty':
        ds.write_bytes(b'<designspace/>')
    elif case == 'wrong_root':
        ds.write_bytes(ds.read_bytes().replace(b'designspace', b'other'))
    elif case == 'no_filename':
        ds.write_bytes(ds.read_bytes().replace(b'filename=', b'unknown='))
    else:
        ds = project / 'bug817.ufo'
        ds.mkdir()
    _assert_rejected(capfd, ['d', f'_{ds}'], out, 'not a valid designspace')


@pytest.mark.parametrize('name', [
    'bug817.designspace', 'bug817.subset', 'source_fonts/SourceCode_Black.otf',
])
def test_input_as_output(project, capfd, name):
    ds = project / 'bug817.designspace'
    glyphs = project / 'bug817.subset'
    alias = os.path.join(project, '.', name)
    args = ['d', f'_{ds}', 'i', f'_{glyphs}', 'o', f'_{alias}']
    _assert_rejected(capfd, args, project / name, 'cannot be the same')


@pytest.mark.parametrize('hardlink', [False, True])
def test_default_output_alias(project, capfd, hardlink):
    ds = project / 'bug817.designspace'
    out = project / 'bug817.otf'
    if hardlink:
        os.link(ds, out)
    else:
        ds = ds.rename(out)
    _assert_rejected(capfd, ['d', f'_{ds}'], out, 'same as the designspace')
    assert ds.samefile(out)


def test_output_check_error(project, monkeypatch):
    ds = project / 'bug817.designspace'
    before = ds.read_bytes()

    def fail_comparison(left, right):
        raise PermissionError('cannot determine file identity')

    monkeypatch.setattr(os.path, 'samefile', fail_comparison)
    with pytest.raises(SystemExit) as error:
        buildcff2vf.main(['-d', str(ds), '-o', str(ds)])
    assert error.value.code == 2
    assert ds.read_bytes() == before


def test_direct_otf_in_ufo_directory(project):
    # A direct OTF takes precedence over otfFinder's .ufo substitution.
    ds = project / 'bug817.designspace'
    (project / 'source_fonts').rename(project / 'archive.ufo')
    ds.write_bytes(ds.read_bytes().replace(b'source_fonts/', b'archive.ufo/')
                   .replace(b'.ufo"', b'.otf"'))
    out = project / 'archive.otf/SourceCode_Regular.otf'
    out.parent.mkdir()
    out.write_bytes(b'previous build')
    runner(CMD + ['-o', 'd', f'_{ds}', 'o', f'_{out}'])
    assert out.read_bytes().startswith(b'OTTO')
