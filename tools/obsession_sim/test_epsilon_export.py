"""Exercise real observer/export with a forced hot donor and queued cold receivers."""
from pathlib import Path
import gzip
import json
import sys
import shutil
import numpy as np
from . import epsilon_experiment as observer
from . import experiment as runtime
ROOT=Path(__file__).resolve().parents[2]

def test_numpy_observer_json_round_trip(tmp_path):
    path=tmp_path/'numpy.json'
    observer.write(path,dict(integer=np.int64(3),floating=np.float64(.5),boolean=np.bool_(True),array=np.array([1,2],dtype=np.int32)))
    assert json.loads(path.read_text())==dict(integer=3,floating=.5,boolean=True,array=[1,2])









