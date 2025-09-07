#Task 1
import logging

logger = logging.getLogger(__name__ + "_parameter_log")
logger.setLevel(logging.INFO)
logger.addHandler(logging.FileHandler("assignment3/decorator.log", "a"))

def logger_decorator(func):
    def wrapper(*args, **kwargs):
        func_name = func.__name__
        positional = list(args) if args else "none"
        keyword = kwargs if kwargs else "none"
        result = func(*args, **kwargs)
        logger.info(
            f"function: {func_name} | positional parameters: {positional} | "
            f"keyword parameters: {keyword} | return: {result}"
        )
        return result
    return wrapper

@logger_decorator
def say_hello():
    print("Hello, World!")

@logger_decorator
def check_args(*args):
    return True

@logger_decorator
def keyword_returner(**kwargs):
    return logger_decorator

if __name__ == "__main__":
    say_hello()
    check_args(1, 2, 3)
    keyword_returner(name="Anya", age=17)
