import server
from fastapi.testclient import TestClient
from pathlib import Path

C = TestClient(server.APP)


def _new(humans=2):
    server.ROOMS.clear()
    host = C.post('/api/new', json={'name':'Host','humans':humans,'city':'berlin','mission':1}).json()
    guest = C.post('/api/join', json={'name':'Guest','code':host['code']}).json() if humans>1 else None
    return host, guest, server.ROOMS[host['code']]


def test_received_card_marker_only_visible_to_owner():
    h,g,r=_new()
    server.start_game(r)
    first=r.players[0].hand[0]
    r.players[0].last_received=first
    owner=server.snapshot(r,0)
    guest=server.snapshot(r,1)
    assert owner['players'][0]['last_received']==first
    assert guest['players'][0]['last_received'] is None
    assert guest['players'][0]['hand'][0]['id'] is None
    r.players[0].hand.remove(first)
    assert server.snapshot(r,0)['players'][0]['last_received'] is None


def test_host_can_retry_during_play_without_losing_guest_credentials():
    h,g,r=_new()
    started=C.post('/api/action',json={'code':h['code'],'token':h['token'],'type':'begin'})
    assert started.status_code==200, started.text
    denied=C.post('/api/action',json={'code':h['code'],'token':g['token'],'type':'retry'})
    assert denied.status_code==400
    retried=C.post('/api/action',json={'code':h['code'],'token':h['token'],'type':'retry'})
    assert retried.status_code==200, retried.text
    s=retried.json()
    assert s['phase']=='lobby' and s['city']=='berlin' and s['mission']==1
    assert s['human_joined']==2 and s['is_owner']
    assert len(server.ROOMS[h['code']].players)==2
    guest_state=C.get('/api/state',params={'code':h['code'],'token':g['token']})
    assert guest_state.status_code==200
    assert guest_state.json()['phase']=='lobby'


def test_frontend_received_tag_and_retry_confirmation():
    app=(Path(__file__).resolve().parents[1]/'static/app.js').read_text()
    assert 'justReceived=c.id===p.last_received' in app
    assert 'received-tag' in app
    assert 'data-do="retry_confirm"' in app
    assert 'data-do="confirm_retry"' in app
    assert "overlay='retry';render()" in app
