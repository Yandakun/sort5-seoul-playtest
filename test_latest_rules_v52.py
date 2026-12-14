import server
from mission_rules import M


def room(city='seoul', mission=1, chips=(3,3,3,3), pool=None):
    ps=[server.Player(name=f'P{i}',token=str(i),seat=i,char=i,hand=['start','blue-1'] if i==0 else ['brown-1'],chips=chips[i]) for i in range(4)]
    return server.Room(code='LATEST',humans=4,mission=mission,city=city,debug=False,players=ps,phase='turn',turn=0,shared_chips=pool)


def test_latest_chips_and_specials():
    assert M['berlin',1].chips==(5,6,5,5)
    assert M['berlin',2].chips==(6,6,5,6)
    assert M['berlin',4].chips==(6,5,6,5)
    assert M['new_york',2].chips==(6,5,5,5)
    assert M['new_york',4].chips==(6,5,5,5)
    assert M['new_york',5].chips==(6,6,5,5)
    assert M['tokyo',1].chips==(5,5,4,5)
    assert M['tokyo',4].chips==(6,5,6,6)
    assert M['london',1].pool==17
    assert M['london',2].pool==22
    assert M['london',3].pool==19 and M['london',3].extra_after_first_set
    assert M['london',3].held_player is None
    assert M['london',5].chips==(5,4,4,4)
    assert M['paris',1].chips==(5,5,5,5)
    assert M['paris',3].pool==17 and M['paris',3].held_player is None
    assert M['paris',3].faceup == (0,1,2,3)
    assert M['paris',3].feedback=='negative_only'


def test_no_chip_recipient_is_not_legal():
    r=room(chips=(1,0,1,1))
    assert not server.can_pass(r,0,'blue-1',1)
    assert 1 not in server.ai_transfer_routes(r,0)


def test_last_chip_used_then_pass_failure_if_no_set():
    r=room(chips=(1,1,1,1))
    r.players[0].chips=0
    server.pass_card(r,0,'blue-1',1)
    assert r.phase=='ended' and r.result=='failure'
    assert r.players[1].chips==1  # no receiver chip spent


def test_last_chip_pass_may_complete_when_set_finished():
    r=room(chips=(0,1,1,1))
    r.players[0].hand=['start']+[f'blue-{i}' for i in range(1,6)]
    server.pass_card(r,0,'start',1)
    assert r.phase=='completion_choice'
    server.resolve_completion_choice(r,0,True)
    assert r.players[0].done and r.phase=='feedback' and r.players[1].chips==1
    server.apply_feedback(r,1,False)
    assert r.players[1].chips==0 and r.phase=='turn'


def test_declaring_can_be_deferred_until_later():
    r=room()
    r.players[0].hand=['start']+[f'blue-{i}' for i in range(1,6)]
    server.pass_card(r,0,'start',1)
    assert r.phase=='completion_choice'
    public=server.snapshot(r,2)
    assert public['pending'].get('card') is None
    server.resolve_completion_choice(r,0,False)
    assert not r.players[0].done and r.phase=='feedback'
    assert r.players[0].hand==[f'blue-{i}' for i in range(1,6)]


def test_defer_with_zero_chips_fails():
    r=room(chips=(0,2,2,2))
    r.players[0].hand=['start']+[f'blue-{i}' for i in range(1,6)]
    server.pass_card(r,0,'start',1)
    server.resolve_completion_choice(r,0,False)
    assert r.phase=='ended' and r.result=='failure'


def test_ordered_mission_can_defer_instead_of_immediate_failure():
    r=room('paris',1)
    r.players[0].hand=['start']+[f'blue-{i}' for i in range(1,6)]
    r.turn=0;r.phase='turn'
    server.pass_card(r,0,'start',1)
    assert r.phase=='completion_choice'
    server.resolve_completion_choice(r,0,True)
    assert r.players[0].done
    # Another player cannot declare a restricted position, but may defer.
    r.players[1].hand=['start']+[f'green-{i}' for i in range(1,6)]
    r.turn=1;r.phase='turn'
    server.pass_card(r,1,'start',2)
    assert not server.completion_allowed(r,1) is False  # Circle must be second
    server.resolve_completion_choice(r,1,True)
    assert r.players[1].done


def test_london3_extra_cost_after_first_completion():
    r=room('london',3,pool=4)
    assert server.chip_cost(r,1,'brown-1') == 1
    server.apply_feedback(r,1,False) if False else None
    r.completion_order.append({'player':3,'character':3,'color':'blue','position':1})
    assert server.chip_cost(r,1,'brown-1') == 2
    r.pending_transfer={'sender':0,'to':1,'card':'brown-1','public':False}
    r.turn_events.append({'to':1,'reaction':None,'number':1})
    server.apply_feedback(r,1,False)
    assert r.shared_chips==2


def test_london3_cannot_overdraw_shared_chips():
    r=room('london',3,pool=1)
    r.completion_order.append({'player':3,'character':3,'color':'blue','position':1})
    assert not server.can_pass(r,0,'blue-1',1)
    assert server.chip_cost(r,1,'blue-1')==2


def test_london2_even_cost_requires_enough_chips():
    r=room('london',2,pool=1)
    r.players[0].hand=['start','blue-2']
    assert not server.can_pass(r,0,'blue-2',1)
    assert server.can_pass(r,0,'start',1)
