from http_router import route
assert route('/health') == (200, {'status': 'ok'})
assert route('/bad')[0] == 404
print('Routing tests passed')
