from fastapi.testclient import TestClient
from backend.main import app
from backend.routers.auth_router import attempts

def test_browser_session_csrf_and_revocation():
    attempts.clear()
    with TestClient(app) as client:
        res=client.post('/api/auth/login',json={'username':'admin','password':'admin123'},headers={'X-StudentHub-Client':'browser'})
        assert res.status_code==200
        assert res.json()['access_token'] is None
        assert 'httponly' in res.headers.get_list('set-cookie')[0].lower()
        assert client.get('/api/auth/me').status_code==200
        assert client.post('/api/auth/logout').status_code==403
        assert client.post('/api/auth/logout',headers={'X-CSRF-Token':client.cookies['studenthub_csrf']}).status_code==200
        assert client.get('/api/auth/me').status_code==401

def test_requests_and_password_rotation():
    attempts.clear()
    with TestClient(app) as client:
        data={'name':'Research Club','description':'Faculty approval pending verification','email':'test@example.org'}
        r=client.post('/api/space-requests',json=data)
        assert r.status_code==201
        rid=r.json()['id']
        assert client.get('/api/admin/space-requests').status_code==401
        token=client.post('/api/auth/login',json={'username':'admin','password':'admin123'}).json()['access_token']
        h={'Authorization':'Bearer '+token}
        assert client.put(f'/api/admin/space-requests/{rid}',json={'status':'approved'},headers=h).status_code==200
        assert client.put(f'/api/admin/space-requests/{rid}',json={'status':'approved'},headers=h).status_code==409
        new=client.post('/api/admin/managers',json={'username':'new_test_manager'},headers=h)
        assert new.status_code==201
        pw=new.json()['temporary_password']
        token=client.post('/api/auth/login',json={'username':'new_test_manager','password':pw}).json()['access_token']
        mh={'Authorization':'Bearer '+token}
        assert client.get('/api/manager/notices',headers=mh).status_code==403
        assert client.post('/api/auth/change-password',json={'old_password':pw,'new_password':'NewUniquePass123!'},headers=mh).status_code==200
        assert client.get('/api/auth/me',headers=mh).status_code==401

def test_bad_upload():
    attempts.clear()
    with TestClient(app) as client:
        token=client.post('/api/auth/login',json={'username':'admin','password':'admin123'}).json()['access_token']
        h={'Authorization':'Bearer '+token}
        assert client.post('/api/upload',files={'file':('bad.pdf',b'not pdf','application/pdf')},headers=h).status_code==400
