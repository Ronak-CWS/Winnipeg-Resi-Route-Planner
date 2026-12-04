from scripts.check_truck_boundary_feedback import check_day


def sample(owners):
    rows = []
    for truck, pickups in owners.items():
        loads = [{'pickups':2,'capacity':3,'minimum_fill_met':True,'unloaded':'15:00'}]
        rows.append({'id':truck,'equipment':'ASL','receiver_windows_met':True,
                     'addresses_passed':len(pickups),'loads':loads,
                     'stops':[{'AddressId':i,'PickupType':'ASL','PickupRoad':'Example'} for i in pickups]})
    return {'routes':rows,'settings':{'garbage':{'planned_loads':1,'daily_capacity':{'ASL':{'maximum':10}}}},
            'return_window':{'streams':{'garbage':{'early':0,'late':0,'unverified':0}}}}


def test_saved_examples_survive_truck_renumbering_but_detect_lost_cohesion():
    original = sample({'A':['1','2'], 'B':['3']})
    cases = [{'name':'block','equipment':'ASL','address_ids':['1','2'],'separate_from':['adjacent']},
             {'name':'adjacent','equipment':'ASL','address_ids':['3']}]
    assert not check_day(original, sample({'Z':['1','2'],'X':['3']}), cases)['issues']
    report = check_day(original,sample({'Z':['1'],'X':['2','3']}),cases)
    assert any('interior split' in issue for issue in report['issues'])


def test_feedback_comparison_protects_unchanged_source_pickups_and_access_holds():
    original = sample({'A':['1','2']})
    changed = sample({'A':['1','2']})
    changed['routes'][0]['stops'][0]['PickupRoad']='Other road'
    original['pending_pickups']=[{'AddressId':'held'}]
    issues = check_day(original,changed,[])['issues']
    assert any('pickup or equipment' in x for x in issues)
    assert any('Pending' in x for x in issues)
