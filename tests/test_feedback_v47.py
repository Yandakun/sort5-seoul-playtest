import server


def room_with_reactions():
    r=server.Room(code='UNIT', humans=0, city='berlin', mission=1, debug=False)
    server.start_game(r)
    r.move_count=4
    return r


def test_sender_remembers_green_and_red_for_every_color():
    r=room_with_reactions()
    r.evidence=[{'sender':0,'to':1,'color':'brown','positive':True,'public':False,'step':3},
                {'sender':0,'to':2,'color':'brown','positive':False,'public':False,'step':3}]
    assert server.feedback_priority_v47(r,0,1,'brown')>0
    assert server.feedback_priority_v47(r,0,2,'brown')<0
    assert server.feedback_priority_v47(r,0,1,'blue')==0


def test_private_feedback_does_not_reveal_color_to_third_party():
    r=room_with_reactions()
    r.evidence=[{'sender':0,'to':1,'color':'brown','positive':True,'public':False,'step':3}]
    assert server.feedback_priority_v47(r,2,1,'brown')==0
    r.evidence[0]['public']=True
    assert server.feedback_priority_v47(r,2,1,'brown')>0


def test_conflicting_green_is_not_a_permanent_goal_lock():
    r=room_with_reactions()
    r.evidence=[{'sender':0,'to':1,'color':'brown','positive':True,'public':False,'step':2},
                {'sender':0,'to':2,'color':'brown','positive':True,'public':False,'step':4}]
    assert server.feedback_priority_v47(r,0,1,'brown')>0
    assert server.feedback_priority_v47(r,0,2,'brown')>0
    assert server.feedback_priority_v47(r,0,2,'brown')>server.feedback_priority_v47(r,0,1,'brown')


def test_forced_red_does_not_become_negative_preference():
    r=server.Room(code='UNIT', humans=0, city='berlin', mission=5, debug=False)
    server.start_game(r)
    r.evidence=[{'sender':0,'to':1,'color':'brown','positive':False,'public':True,'step':1}]
    assert server.feedback_priority_v47(r,0,1,'brown')==0
