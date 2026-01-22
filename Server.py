import socket, threading
from datetime import datetime
HOST = "0.0.0.0"
PORT = 65432
BOT_NAME = 'CHEDWARDS'
clients = {}


def broadcast(message):
    for client in list(clients.keys()):
        try:
            client.sendall(message)
        except:
            clients.pop(client, None)

import random
Ranks = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
def create_deck():
    return Ranks * 4

def card_val(card):
    if card in ['J', 'Q', 'K']:
        return 10
    if card == 'A':
        return 11
    return int(card)

def hand_val(hand):
    value = sum(card_val(card) for card in hand)
    aces = hand.count('A')
    while value> 21 and aces:
        value -=10
        aces-=1
    return value

def bj_deal(username):
    deck = create_deck()
    random.shuffle(deck)

    player = [deck.pop(), deck.pop()]
    dealer = [deck.pop(), deck.pop()]

    player_total = hand_val(player)
    dealer_total = hand_val(dealer)

    while dealer_total < 17:
        dealer.append(deck.pop())
        dealer_total = hand_val(dealer)

    response = (f"{BOT_NAME}: 🃏 Blackjack Deal\n"
        f"You ({username}): {' '.join(player)} ({player_total})\n"
        f"Dealer: {' '.join(dealer)} ({dealer_total})\n")
    if player_total > 21:
        response += 'Result: You Busted!'
    elif dealer_total >21 or player_total >dealer_total:
        response+='Result: You Win!'
    elif player_total < dealer_total:
        response+= 'Result: Dealer Wins!'
    else:
        response += 'Result: You Push!'
    return response



def handle_bot(command, username):
    command = command.lower().strip()
    if command == 'tell me a joke' :
        return 'Ryan Miller'
    elif command == 'deal me in':
        return bj_deal(username)



def handle_client(conn):
    username = clients.get(conn, 'Unknown')
    while True:
        try:
            message = conn.recv(1024)
            if not message:
                break
            decoded = message.decode().strip()
            if decoded.startswith('/bot'):
                command = decoded[4:].strip()
                bot_response = handle_bot(command, username)
                if bot_response:
                    broadcast((bot_response + '\n').encode())
                continue
            timestamp = datetime.now().strftime('%I:%M %p')
            formatted = f"[{timestamp}] {username}: {message.decode()}"
            broadcast((formatted + '\n').encode())
        except:
            break
    clients.pop(conn, None)
    leave_msg = f"[SERVER] {username} left the chat \n({user_count} users online"
    broadcast((leave_msg+ '\n').encode())
    conn.close()

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()
print("server is listening...")

while True:
    conn, addr = server.accept()

    username = conn.recv(1024).decode().strip()
    clients[conn] = username
    user_count = len(clients)
    join_msg = f"[SERVER] {username} joined the chat \n({user_count} users online)"
    broadcast((join_msg+ '\n').encode())

    threading.Thread(
        target=handle_client,
        args=(conn,),
        daemon=True
    ).start()