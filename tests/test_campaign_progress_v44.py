import pytest
import server
from fastapi.testclient import TestClient
from mission_rules import CITY_ORDER

client = TestClient(server.APP)

@pytest.mark.parametrize('city', CITY_ORDER[:-1])
def test_city_five_advances_to_next_city(city):
    server.ROOMS.clear()
    created=client.post('/api/new',json={'name':'Host','humans':1,'city':city,'mission':5})
    assert created.status_code==200,created.text
    data=created.json()
    room=server.ROOMS[data['code']]
    room.phase='ended';room.result='success'
    res=client.post('/api/action',json={'code':data['code'],'token':data['token'],'type':'next'})
    assert res.status_code==200,res.text
    assert res.json()['city']==CITY_ORDER[CITY_ORDER.index(city)+1]
    assert res.json()['mission']==1
    assert res.json()['phase']=='lobby'


def test_paris_five_is_end_of_campaign():
    server.ROOMS.clear()
    data=client.post('/api/new',json={'name':'Host','humans':1,'city':'paris','mission':5}).json()
    room=server.ROOMS[data['code']];room.phase='ended';room.result='success'
    res=client.post('/api/action',json={'code':data['code'],'token':data['token'],'type':'next'})
    assert res.status_code==400
    assert '30 missions' in res.json()['detail']


def test_mission_four_advances_within_city():
    server.ROOMS.clear()
    data=client.post('/api/new',json={'name':'Host','humans':1,'city':'seoul','mission':4}).json()
    room=server.ROOMS[data['code']];room.phase='ended';room.result='success'
    res=client.post('/api/action',json={'code':data['code'],'token':data['token'],'type':'next'})
    assert res.status_code==200
    assert (res.json()['city'],res.json()['mission'])==('seoul',5)


def test_non_host_cannot_advance_campaign():
    server.ROOMS.clear()
    d=client.post('/api/new',json={'name':'Host','humans':2,'city':'seoul','mission':5}).json()
    other=client.post('/api/join',json={'name':'Guest','code':d['code']}).json()
    room=server.ROOMS[d['code']];room.phase='ended';room.result='success'
    res=client.post('/api/action',json={'code':d['code'],'token':other['token'],'type':'next'})
    assert res.status_code==400
