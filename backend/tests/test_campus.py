from fastapi.testclient import TestClient
from backend.main import app
from backend.routers.auth_router import attempts
from backend.campus_seed import demo_png
from backend.routers.campus_router import RULES

def login(client,username,password):
    attempts.clear()
    r=client.post('/api/auth/login',json={'username':username,'password':password})
    assert r.status_code==200,r.text
    return {'Authorization':'Bearer '+r.json()['access_token']}

def test_demo_categories_and_assets():
    with TestClient(app) as c:
        for kind in RULES:
            r=c.get('/api/campus/listings',params={'kind':kind})
            assert r.status_code==200,r.text
            assert r.json()['total']>=4
            for item in r.json()['items']:
                assert item['demo']
                assert c.get('/api/campus/listings/'+str(item['id'])).status_code==200
                for name in item['files']:
                    assert c.get('/api/campus/files/'+name).status_code==200
        assert c.get('/api/campus/listings?kind=housing&max_price=6000').json()['total']==1
        assert c.get('/api/campus/listings?kind=housing&field=occupancy&value=Girls').json()['total']==2

def test_student_moderation_and_private_upload():
    with TestClient(app) as c:
        student=login(c,'demo_student','DemoStudent123!')
        admin=login(c,'admin','admin123')
        manager=login(c,'cse_manager','manager123')
        assert c.get('/api/admin/managers',headers=student).status_code==403
        assert c.post('/api/campus/files',files={'file':('bad.png',b'bad')},headers=student).status_code==400
        f=c.post('/api/campus/files',files={'file':('item.png',demo_png((10,20,30)))},headers=student)
        assert f.status_code==200,f.text
        name=f.json()['name']
        assert c.get('/api/campus/files/'+name).status_code==404
        assert c.get('/api/campus/private-files/'+name,headers=manager).status_code==403
        space=c.get('/api/campus/spaces/lost').json()[0]['id']
        data=dict(kind='lost',space_id=space,title='Test found umbrella',description='Found at the library entrance.',details=dict(item_category='Other',location='Library',date='2026-12-01',contact='private@example.invalid'),files=[name],status='Found')
        assert c.post('/api/campus/listings',json={**data,'status':'Claimed'},headers=student).status_code==400
        r=c.post('/api/campus/listings',json=data,headers=student)
        assert r.status_code==201,r.text
        id=r.json()['id']
        assert c.get(f'/api/campus/listings/{id}').status_code==404
        assert c.patch(f'/api/campus/review/{id}',json={'decision':'approved'},headers=manager).status_code==403
        assert c.patch(f'/api/campus/review/{id}',json={'decision':'approved'},headers=student).status_code==403
        assert c.get('/api/campus/private-files/'+name,headers=admin).status_code==200
        assert c.patch(f'/api/campus/review/{id}',json={'decision':'approved'},headers=admin).status_code==200
        assert 'contact' not in c.get(f'/api/campus/listings/{id}').json()['details']
        assert c.get('/api/campus/files/'+name).status_code==200
        assert c.put(f'/api/campus/saved/{id}',headers=student).status_code==200
        assert c.get('/api/campus/saved',headers=student).json()[0]['id']==id
        assert c.patch(f'/api/campus/review/{id}',json={'decision':'archived'},headers=admin).status_code==200
        assert c.get('/api/campus/files/'+name).status_code==404

def test_registration_activation_and_reset():
    with TestClient(app) as c:
        attempts.clear()
        data={'username':'campus_test_student','password':'TestStudent1234!','full_name':'Test Student','email':'teststudent@example.invalid'}
        assert c.post('/api/campus/register',json=data).status_code==201
        assert c.post('/api/auth/login',json={k:data[k] for k in ('username','password')}).status_code==403
        admin=login(c,'admin','admin123')
        id=next(x['id'] for x in c.get('/api/campus/students',headers=admin).json() if x['username']==data['username'])
        assert c.patch(f'/api/campus/students/{id}',json={'active':True},headers=admin).status_code==200
        h=login(c,data['username'],data['password'])
        assert c.get('/api/campus/profile',headers=h).status_code==200
        assert c.post(f'/api/campus/students/{id}/reset-password',headers=admin).status_code==200
        assert c.get('/api/campus/profile',headers=h).status_code==401

def test_spa_routes():
    with TestClient(app) as c:
        for path in ['/','/campus','/campus/lost','/campus/housing','/campus/events','/campus/jobs','/campus/materials','/campus/academic','/campus/market','/campus/community','/campus/item/1','/student/login','/campus/account','/campus/new/lost','/campus/edit/lost/1','/manager/dashboard','/admin/dashboard']:
            assert c.get(path).status_code==200

def test_claim_and_contact_flow():
    with TestClient(app) as c:
        student=login(c,'demo_student','DemoStudent123!')
        admin=login(c,'admin','admin123')
        lost=next(x for x in c.get('/api/campus/listings?kind=lost').json()['items'] if x['status']=='Found')
        id=lost['id']
        assert c.post(f'/api/campus/listings/{id}/requests',json={'kind':'claim','message':'I can describe the distinguishing mark.'},headers=student).status_code==200
        assert c.post(f'/api/campus/listings/{id}/requests',json={'kind':'claim','message':'Duplicate request.'},headers=student).status_code==409
        r=next(x for x in c.get('/api/campus/requests',headers=admin).json() if x['listing_id']==id)
        assert c.patch(f"/api/campus/requests/{r['id']}",json={'decision':'approved'},headers=admin).status_code==200
        assert c.get(f'/api/campus/listings/{id}').json()['status']=='Claimed'

def test_account_notice_saves():
    with TestClient(app) as c:
        h=login(c,'demo_student','DemoStudent123!')
        id=c.get('/api/notices/search').json()[0]['id']
        assert c.put(f'/api/campus/notice-saves/{id}',headers=h).status_code==200
        assert id in c.get('/api/campus/notice-saves',headers=h).json()
        assert c.delete(f'/api/campus/notice-saves/{id}',headers=h).status_code==200
