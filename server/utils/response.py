from flask import jsonify


def success(data=None, message='success'):
    """成功响应"""
    result = {'code': 200, 'message': message}
    if data is not None:
        result['data'] = data
    return jsonify(result)


def error(message='error', code=400):
    """错误响应"""
    return jsonify({'code': code, 'message': message}), code
