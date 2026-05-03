import tushare as ts
from params import token


def init(token=token):
    ts.set_token(token)
