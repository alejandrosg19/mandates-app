from unittest.mock import patch, MagicMock
import json
from melitk.kvsclient.exceptions import KeyNotFoundError

@patch('app.mandates.views.get_database_client')
@patch('app.mandates.views.new_workqueue_standard_producer')
def test_start_task(mock_producer, mock_db_client, client):
    mock_db_client.return_value.get.return_value = MagicMock(value={'some': 'config'})
    mock_db_client.return_value.get.return_value = MagicMock(value=[])
    mock_producer.return_value.produce.return_value = MagicMock(task_id='mocked_task_id')

    response = client.post('/mandates/start-task')
    assert response.status_code == 201
    data = json.loads(response.data)
    assert 'id' in data
    assert data['status'] == 'queued'
    assert data['queue_task_id'] == 'mocked_task_id'

@patch('app.mandates.views.get_database_client')
def test_get_task_success(mock_db_client, client):
    mock_db_client.return_value.get.return_value = MagicMock(value={'task': 'data'})

    response = client.get('/mandates/get_task/123')
    assert response.status_code == 200
    assert json.loads(response.data) == {'task': 'data'}

@patch('app.mandates.views.get_database_client')
def test_get_task_not_found(mock_db_client, client):
    mock_db_client.return_value.get.side_effect = KeyNotFoundError()

    response = client.get('/mandates/get_task/123')
    assert response.status_code == 404

@patch('app.mandates.views.get_database_client')
def test_config_get(mock_db_client, client):
    mock_db_client.return_value.get.return_value = MagicMock(value={'some': 'config'})

    response = client.get('/mandates/config')
    assert response.status_code == 200
    assert json.loads(response.data) == {'some': 'config'}

@patch('app.mandates.views.get_database_client')
def test_config_post(mock_db_client, client):
    new_config = {'new': 'config'}
    response = client.post('/mandates/config', json=new_config)
    assert response.status_code == 200
    assert json.loads(response.data) == new_config
    mock_db_client.return_value.update.assert_called_once()

@patch('app.mandates.views.start_background_generation')
@patch('app.mandates.views.WQWorker.build_accept_task_assignment')
def test_accept_task(mock_worker, mock_start_background_generation, client):
    mock_worker.return_value = 'mocked_response'
    mock_start_background_generation.return_value.build_accept_task_assignment.return_value = 'mocked_response'

    response = client.post('/mandates/accept_task', json={'id': 'someid'})
    assert response.status_code == 200
    assert response.data == b'mocked_response'

def test_index(client):
    response = client.get('/mandates')
    assert response.status_code == 200
    assert b'<!doctype html>' in response.data
