import socket
import threading

HOST = '127.0.0.1'
PORT = 65432
clients = {} 

def broadcast_to_room(room, message, exclude_conn=None):
    for conn, info in list(clients.items()):
        if info['room'] == room and conn != exclude_conn:
            try:
                conn.sendall(message.encode())
            except:
                continue

def handle_client(conn, addr):
    print(f"\033[92m[NEW CONNECTION]\033[0m {addr}")
    clients[conn] = {'user': f"Guest_{addr[1]}", 'room': None}
    
    while True:
        try:
            data = conn.recv(1024)
            if not data:
                break
            
            msg = data.decode().strip()
            if not msg:
                continue
                
            user = clients[conn]['user']
            room = clients[conn]['room']
            
            print(f"[RECV] {user} in {room}: {msg}")
            
            parts = msg.split()
            command = parts[0].upper()

            if command == "JOIN":
                if len(parts) >= 3:
                    target_room, target_user = parts[1], parts[2]
                    name_exists = any(
                        info['room'] == target_room and info['user'] == target_user 
                        for c, info in clients.items()
                    )
                    
                    if name_exists:
                        conn.sendall(b"RTPC 409 NAME_IN_USE\r\n")
                    else:
                        if room:
                            broadcast_to_room(room, f"PUSH System: '{user}' left {room}.\r\n", conn)
                        
                        clients[conn]['user'] = target_user
                        clients[conn]['room'] = target_room
                        conn.sendall(f"RTPC 200 JOINED {target_room}\r\n".encode())
                        broadcast_to_room(target_room, f"PUSH System: '{target_user}' joined {target_room}.\r\n")
                else:
                    conn.sendall(b"RTPC 400 MISSING_NAME_OR_ROOM\r\n")
                    
            elif command == "MSG":
                if room:
                    if len(parts) >= 2:
                        text = msg.split(" ", 1)[1]
                        conn.sendall(b"RTPC 200 OK\r\n")
                        broadcast_to_room(room, f"PUSH {user}: {text}\r\n")
                    else:
                        conn.sendall(b"RTPC 400 MISSING_MESSAGE\r\n")
                else:
                    conn.sendall(b"RTPC 403 NOT_IN_ROOM\r\n")
                    
            elif command == "DM":
                if room:
                    if len(parts) >= 3:
                        target_user = parts[1]
                        text = msg.split(" ", 2)[2]
                        
                        target_conn = next(
                            (c for c, info in clients.items() if info['room'] == room and info['user'] == target_user), 
                            None
                        )
                        if target_conn:
                            if target_conn == conn:
                                conn.sendall(f"PUSH_DM You (to yourself): {text}\r\n".encode())
                            else:
                                target_conn.sendall(f"PUSH_DM {user}: {text}\r\n".encode())
                                conn.sendall(f"PUSH_DM You -> {target_user}: {text}\r\n".encode())
                        else:
                            conn.sendall(b"RTPC 404 USER_NOT_FOUND\r\n")
                    else:
                        conn.sendall(b"RTPC 400 ERROR_FORMAT\r\n")
                else:
                    conn.sendall(b"RTPC 403 NOT_IN_ROOM\r\n")
            
            elif command == "LIST":
                if room:
                    users_in_room = [info['user'] for c, info in clients.items() if info['room'] == room]
                    users_str = ",".join(users_in_room)
                    conn.sendall(f"RTPC 200 LIST {users_str}\r\n".encode())
                else:
                    conn.sendall(b"RTPC 403 NOT_IN_ROOM\r\n")
                
            elif command == "LEAVE":
                conn.sendall(b"RTPC 200 OK\r\n")
                break
                
            else:
                conn.sendall(b"RTPC 400 UNKNOWN_COMMAND\r\n")
                
        except Exception as e:
            break

    if conn in clients and clients[conn]['room']:
        broadcast_to_room(clients[conn]['room'], f"PUSH System: '{clients[conn]['user']}' disconnected.\r\n")
    del clients[conn]
    conn.close()

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"\033[92m[SERVER STARTED]\033[0m Listening on {HOST}:{PORT}")
    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()