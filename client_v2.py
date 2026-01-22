import socket, threading, tkinter as tk
from tkinter import simpledialog, scrolledtext
from queue import Queue


HOST = "10.52.5.166"
PORT = 65432

root = tk.Tk()
root.withdraw()
username = simpledialog.askstring('Username', 'Enter Your username', parent = root)


if not username:
    root.destroy()
    exit()
root.deiconify()

root.title('Chedr')

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
try:
    client.connect((HOST,PORT))
    client.sendall(username.encode())
    print('connected')
except:
    print('Server not found')
    root.destroy()
    exit()

message_queue = Queue()




chat_area = scrolledtext.ScrolledText(root, state = 'disabled')
chat_area.pack(padx=10,pady=10)

msg_entry = tk.Entry(root)
msg_entry.pack(fill=tk.X, padx=10)
msg_entry.focus_set()

def send_message(event=None):
    message = msg_entry.get().strip()
    if not message:
        return

    print('sending message')

    try:
        client.sendall(message.encode())
    except ConnectionResetError:
        print("Server closed connection")
        msg_entry.config(state='disabled')  # disable typing instead
        return
    except Exception as e:
        print("Send error:", e)
        return

    msg_entry.delete(0, tk.END)

msg_entry.bind('<Return>', send_message)

def recieve_messages():
    while True:
        try:
            message = client.recv(1024).decode()
            message_queue.put(message)

        except:
            break

def process_messages():
    while not message_queue.empty():
        message = message_queue.get()
        print('gui updating:', message)
        chat_area.config(state='normal')
        chat_area.insert(tk.END, message + '\n')
        chat_area.config(state='disabled')
        chat_area.yview(tk.END)
    root.after(100,process_messages)

threading.Thread(target = recieve_messages, daemon=True).start()
process_messages()
root.mainloop()

