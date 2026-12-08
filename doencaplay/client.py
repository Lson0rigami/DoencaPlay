"""Run on a friend's Windows or Linux computer with a physical gamepad."""
import argparse
import getpass
import os
import socket
from . import protocol as p


def read_controller(pygame, pad):
    axes = [pad.get_axis(getattr(pygame, 'CONTROLLER_AXIS_' + name))
            for name in ('LEFTX', 'LEFTY', 'RIGHTX', 'RIGHTY', 'TRIGGERLEFT', 'TRIGGERRIGHT')]
    axes = [max(lo, min(hi, int(v))) for v, (lo, hi) in zip(axes, p.LIMITS)]
    def button(name):
        return int(bool(pad.get_button(getattr(pygame, 'CONTROLLER_BUTTON_' + name))))
    buttons = sum(button(name) << i for i, name in enumerate(
        ('A', 'B', 'X', 'Y', 'LEFTSHOULDER', 'RIGHTSHOULDER', 'BACK', 'START',
         'GUIDE', 'LEFTSTICK', 'RIGHTSTICK')))
    axes += [button('DPAD_RIGHT') - button('DPAD_LEFT'),
             button('DPAD_DOWN') - button('DPAD_UP')]
    return {'type': 'state', 'buttons': buttons, 'axes': axes}


def main():
    parser = argparse.ArgumentParser(description='Doencaplay cliente')
    parser.add_argument('host', nargs='?', help='IP do host no Tailscale')
    parser.add_argument('--port', type=int, default=48123)
    parser.add_argument('--controller', type=int, default=0)
    parser.add_argument('--list', action='store_true', help='Lista controles compatíveis')
    args = parser.parse_args()
    os.environ.setdefault('SDL_JOYSTICK_ALLOW_BACKGROUND_EVENTS', '1')
    import pygame
    from pygame._sdl2 import controller
    pygame.display.init()
    controller.init()
    try:
        if args.list:
            for i in range(controller.get_count()):
                if controller.is_controller(i):
                    print(f'{i}: {controller.name_forindex(i)}')
            return
        if not args.host:
            parser.error('Informe o IP do host')
        if not 0 <= args.controller < controller.get_count() or not controller.is_controller(args.controller):
            parser.error('Controle não reconhecido pelo SDL; use --list')
        pad = controller.Controller(args.controller)
        token = getpass.getpass('Código da sala: ')
        with socket.create_connection((args.host, args.port), timeout=5) as sock:
            sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            p.send(sock, {'type': 'hello', 'version': p.VERSION, 'token': token})
            response = p.Reader(sock).receive(5)
            if response.get('type') != 'welcome':
                raise RuntimeError(response.get('message', 'Conexão recusada'))
            print(f"Conectado como controle remoto {response['slot']}. Ctrl+C para sair.")
            sock.settimeout(2)
            screen = pygame.display.set_mode((480, 120))
            pygame.display.set_caption('Doencaplay - controle conectado')
            screen.fill((24, 27, 36))
            pygame.display.flip()
            clock = pygame.time.Clock()
            try:
                running = True
                while running:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            running = False
                    if not running or not pad.attached():
                        break
                    p.send(sock, read_controller(pygame, pad))
                    clock.tick(60)
            finally:
                try:
                    p.send(sock, p.NEUTRAL)
                except OSError:
                    pass
    except KeyboardInterrupt:
        pass
    except (OSError, RuntimeError, ValueError, pygame.error) as exc:
        raise SystemExit(f'Doencaplay: {exc}') from None
    finally:
        controller.quit()
        pygame.display.quit()

if __name__ == '__main__':
    main()
