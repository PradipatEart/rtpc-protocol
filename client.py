import socket
import threading
import sys

HOST = '127.0.0.1'
PORT = 65432

C_RESET = "\033[0m"
C_SYS = "\033[93m"
C_MSG = "\033[96m"
C_DM = "\033[95m"   
C_ERR = "\033[91m"

def receive_messages(sock):
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                break
            
            messages = data.decode().split('\r\n')
            
            for raw_msg in messages:
                if not raw_msg.strip():
                    continue
                    
                sys.stdout.write('\033[2K\r') 
                
                if raw_msg.startswith("PUSH System:"):
                    print(f"{C_SYS}[SERVER] {raw_msg.replace('PUSH System: ', '')}{C_RESET}")
                elif raw_msg.startswith("PUSH_DM "):
                    print(f"{C_DM}[PRIVATE] {raw_msg.replace('PUSH_DM ', '')}{C_RESET}")
                elif raw_msg.startswith("PUSH "):
                    print(f"{C_MSG}[CHAT] {raw_msg.replace('PUSH ', '')}{C_RESET}")
                    
                elif raw_msg.startswith("RTPC 200 JOINED"):
                    print(f"{C_SYS}[SUCCESS] Entered room: {raw_msg.split(' ')[3]}{C_RESET}")
                elif raw_msg.startswith("RTPC 200 LIST"):
                    print(f"{C_SYS}[USERS IN ROOM] {raw_msg.replace('RTPC 200 LIST ', '')}{C_RESET}")
                elif raw_msg == "RTPC 200 OK":
                    pass 
                    
                elif raw_msg.startswith("RTPC 409"):
                    print(f"{C_ERR}[ERROR] Username is already taken in this room!{C_RESET}")
                elif raw_msg.startswith("RTPC 404"):
                    print(f"{C_ERR}[ERROR] User not found in this room!{C_RESET}")
                elif raw_msg.startswith("RTPC 403"):
                    print(f"{C_ERR}[ERROR] You must join a room before using this command!{C_RESET}")
                elif raw_msg.startswith("RTPC 400 MISSING_NAME_OR_ROOM"):
                    print(f"{C_ERR}[ERROR] Invalid command! Usage: JOIN <#room> <name>{C_RESET}")
                elif raw_msg.startswith("RTPC 400 UNKNOWN_COMMAND"):
                    print(f"{C_ERR}[ERROR] Unknown command.{C_RESET}")
                elif raw_msg.startswith("RTPC 400"):
                    print(f"{C_ERR}[ERROR] Invalid message format!{C_RESET}")
                    
            print("Client> ", end="")
            sys.stdout.flush()
        except:
            break

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    try:
        s.connect((HOST, PORT))
        print(f"{C_SYS}=== RTPC Server ==={C_RESET}")
        print(f"{C_SYS}Type 'HELP' to see available commands.\n{C_RESET}")
        
        threading.Thread(target=receive_messages, args=(s,), daemon=True).start()
        
        while True:
            msg = input("Client> ")
            if not msg.strip():
                continue
                
            command = msg.strip().upper()
            
            # ดักจับคำสั่ง HELP ที่ฝั่ง Client ทันที
            if command == "HELP":
                print(f"\n{C_SYS}Available Commands:{C_RESET}")
                print(f"{C_SYS}  JOIN <#room> <name> : Enter a chat room{C_RESET}")
                print(f"{C_SYS}  MSG <text>          : Send a message to the room{C_RESET}")
                print(f"{C_SYS}  DM <name> <text>    : Send a private message to a user{C_RESET}")
                print(f"{C_SYS}  LIST                : Show online users in the room{C_RESET}")
                print(f"{C_SYS}  LEAVE               : Exit the program{C_RESET}")
                print(f"{C_SYS}  HELP                : Show this help menu{C_RESET}\n")
                continue
                
            s.sendall((msg + "\r\n").encode())
            if command == "LEAVE":
                break
    except ConnectionRefusedError:
        print("[ERROR] Server is offline.")