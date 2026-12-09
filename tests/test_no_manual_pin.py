import unittest
from unittest.mock import patch, MagicMock
from doencaplay import invite,streaming
from doencaplay.app import App

class NoManualPin(unittest.TestCase):
    def test_manual_ipv6_invite_can_pair(self):
        ui = MagicMock()
        ui.managed_host_active.return_value = True
        ui.network_busy = ui.host_ready_pending = False
        ui.processes.get.return_value.poll.return_value = None
        ui.direct.get.return_value = True
        ui.host_dual_stack = True
        ui.host_ip.get.return_value = '2606:4700::1'
        ui.app_name.get.return_value = 'Desktop'
        ui.issue_quick_invite.side_effect = lambda descriptor: App.issue_quick_invite(ui, descriptor)
        with patch.object(streaming, 'local_host_running', return_value=True), patch('doencaplay.app.messagebox.askyesno', return_value=True):
            App.copy_invite(ui)
        self.assertEqual(invite.decode_join(ui.room_code), ([('2606:4700::1', True)], 'Desktop', ui.room_pin))
        ui.simple_copy.assert_called_once()

    def test_internet_without_routes_keeps_host_and_withholds_invite(self):
        from doencaplay import routes, portmap
        ui = MagicMock()
        ui.managed_host_active.return_value = True
        with patch.object(routes, 'global_v6', return_value=()), patch.object(portmap, 'prepare', side_effect=portmap.MappingError('WAN na faixa de CGNAT.')):
            App.set_direct_room(ui, *routes.prepare_direct())
        self.assertIn('CGNAT', ui.room_info.set.call_args.args[0])
        self.assertIn('Sem rota', ui.status.set.call_args.args[0])
        ui.issue_quick_invite.assert_not_called()
        ui.stop_host.assert_not_called()

    def test_private_invite_preserves_routes_and_leading_zero(self):
        descriptor=invite.encode_routes(['8.8.8.8','2606:4700:4700::1111'])
        code=invite.encode_quick(descriptor,'0042')
        self.assertEqual(invite.decode_join(code),([('8.8.8.8',True),('2606:4700:4700::1111',True)],'Desktop','0042'))
        self.assertEqual(invite.decode_join(invite.encode('192.168.1.2'))[2],None)
        for invalid in ('123','12345','-123','１２３４'):
            with self.assertRaises(ValueError): invite.encode_quick(descriptor,invalid)
    def test_predefined_pin_passed_without_shell(self):
        with patch.object(streaming,'engine_command',return_value=['Moonlight.exe']):
            self.assertEqual(streaming.quick_pair_command('192.168.1.2',pin='0042'),['Moonlight.exe','pair','192.168.1.2','--pin','0042'])
            with self.assertRaises(ValueError): streaming.quick_pair_command('192.168.1.2',pin='--evil')
    def test_approval_requires_host_confirmation(self):
        ui=MagicMock()
        ui.managed_host_active.return_value=True
        ui.network_busy=False
        ui.room_code='active'
        ui.room_pin='0042'
        ui.room_pin_until=999
        row={'id':'a'*32,'name':'Amigo','address':'192.168.1.2'}
        with patch('doencaplay.app.time.monotonic',return_value=100),patch('doencaplay.app.messagebox.askyesno',return_value=False),patch('doencaplay.app.pairing.approve') as approve:
            App.select_pairing(ui,('admin','secret',[row],'active'))
            ui.network_task.assert_not_called()
            approve.assert_not_called()
        with patch('doencaplay.app.time.monotonic',return_value=100),patch('doencaplay.app.messagebox.askyesno',return_value=True),patch('doencaplay.app.pairing.approve',return_value=True) as approve:
            App.select_pairing(ui,('admin','secret',[row],'active'))
            kind,action=ui.network_task.call_args.args
            self.assertEqual(kind,'pair-result')
            self.assertTrue(action())
            approve.assert_called_once_with('admin','secret','a'*32,'0042','Amigo')
    def test_stale_invite_never_approved(self):
        ui=MagicMock()
        ui.room_code='new'
        ui.managed_host_active.return_value=True
        with patch('doencaplay.app.messagebox.askyesno') as confirm:
            App.select_pairing(ui,('admin','secret',[],'old'))
            confirm.assert_not_called()
            ui.network_task.assert_not_called()

    def test_full_join_reads_internal_pin(self):
        ui=MagicMock()
        ui.network_busy=False
        ui.managed_host_active.return_value=False
        ui.processes={}
        ui.already_paired.get.return_value=False
        ui.invite_code.get.return_value=invite.encode_quick(invite.encode('192.168.1.2'),'0042')
        route=('192.168.1.2','Desktop',False,False,{47989:True,47984:True})
        with patch('doencaplay.app.routes.select',return_value=route) as select,patch('doencaplay.app.streaming.quick_pair') as pair:
            App.simple_join(ui)
            kind,action=ui.network_task.call_args.args
            self.assertEqual(kind,'join-check')
            self.assertEqual(action(),(route,'0042'))
            select.assert_called_once_with([('192.168.1.2',False)],'Desktop',False)
            App.join_checked(ui,(route,'0042'))
            engine,continuation=ui.ensure_engine.call_args.args
            self.assertEqual(engine,'moonlight')
            continuation()
            _,launch=ui.launch.call_args.args
            launch()
            pair.assert_called_once_with('192.168.1.2',False,pin='0042')
