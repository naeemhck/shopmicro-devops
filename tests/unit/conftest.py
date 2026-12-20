import importlib.util, os
def load(name, rel):
    path = os.path.join(os.path.dirname(__file__), rel)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod
