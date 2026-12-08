import unittest
from unittest.mock import patch
from doencaplay import chat

class ChatTests(unittest.TestCase):
    def test_invite_and_roles(self):
        room=chat.Room()
        code=chat.encode('192.168.1.2',room.guest_token,'a'*64)
        self.assertEqual(chat.decode(code),('192.168.1.2',room.guest_token,'a'*64))
        self.assertEqual(room.role(room.host_token),'host')
        self.assertEqual(room.role(room.guest_token),'guest')
        self.assertIsNone(room.role('wrong'))
        for invalid in ('DPCHAT1-!','DP1-abc','DPCHAT1-'+'a'*600):
            with self.assertRaises(ValueError): chat.decode(invalid)
    def test_history_and_host_role(self):
        room=chat.Room()
        room.post('guest','Host','Oi')
        room.post('host','Ignored','Olá')
        self.assertEqual([m['role'] for m in room.messages()],['guest','host'])
        self.assertEqual(room.messages()[1]['name'],'Host')
        with self.assertRaises(ValueError): room.post('guest','x','a'*401)
        with self.assertRaises(ValueError): room.post('guest','x','bad\nmessage')
        with self.assertRaises(ValueError): room.post(None,'x','oi')
    @patch('doencaplay.chat.http.client.HTTPSConnection')
    def test_wrong_certificate_never_sends_token(self,https):
        room=chat.Room()
        conn=https.return_value
        conn.sock.getpeercert.return_value=b'wrong'
        client=chat.Client('127.0.0.1',room.guest_token,'a'*64)
        with self.assertRaises(ValueError): client.messages()
        conn.request.assert_not_called()
        conn.close.assert_called_once()
