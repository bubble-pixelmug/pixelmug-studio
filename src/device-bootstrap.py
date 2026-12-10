# Uploaded by Studio after all project files are verified. Not a firmware boot.py.
import os
import sys
import json
import io

def run(launch_id, nonce):
    prefix = "\x1eSTUDIO:" + nonce + ":"
    def emit_event(method, value):
        if not isinstance(value, str) or not value or len(value) > 512:
            return False
        print(prefix + json.dumps({"launchId": launch_id, "type": method, "value": value}))
        return True
    def state(value, message=""):
        print(prefix + json.dumps({"launchId": launch_id, "state": value, "message": message}))
    def exception(error):
        output = io.StringIO()
        sys.print_exception(error, output)
        # Structured frames keep exception output separate from ordinary print().
        for line in output.getvalue().splitlines():
            print(prefix + json.dumps({"launchId": launch_id, "type": "exception", "message": line}))
        output.close()
    os.chdir("/")
    for path in ("/", "/lib"):
        if path not in sys.path:
            sys.path.insert(0, path)
    previous_event_module = sys.modules.get("mpyvm_event")
    studio_event_module = None
    try:
        import __studio_mpyvm_event__ as studio_event_module
        studio_event_module._emit = emit_event
        sys.modules["mpyvm_event"] = studio_event_module
        with open("/__main__.py", "r") as source:
            code = compile(source.read(), "/__main__.py", "exec")
        namespace = {"__name__": "__main__", "__file__": "/__main__.py"}
        state("running")
        exec(code, namespace, namespace)
        state("completed")
    except KeyboardInterrupt as error:
        exception(error)
        state("stopped", "KeyboardInterrupt")
    except SystemExit as error:
        if not error.args or error.args[0] in (None, 0):
            state("completed")
        else:
            exception(error)
            state("failed", str(error))
    except BaseException as error:
        exception(error)
        state("failed", str(error))
    finally:
        if studio_event_module is not None:
            studio_event_module._emit = None
            if previous_event_module is None:
                sys.modules.pop("mpyvm_event", None)
            else:
                sys.modules["mpyvm_event"] = previous_event_module

