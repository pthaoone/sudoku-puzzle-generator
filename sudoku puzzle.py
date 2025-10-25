import random #thư viện tạo số ngẫu nhiên
import time   #thư viện đo thời gian
import os     #thư viện thao tác với hệ thống file
import functools #thư viện hỗ trợ hàm
import threading #thư viện đa luồng
import webbrowser #thư viện mở trình duyệt
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler #thư viện tạo server HTTP tĩnh

def start_http_server(directory="sudoku", port=0, open_browser=True):
    """Khởi một HTTP server phục vụ `directory`, in link và (tùy chọn) mở trình duyệt."""
    handler = functools.partial(SimpleHTTPRequestHandler, directory=directory) #Tạo handler phục vụ thư mục chỉ định
    server = ThreadingHTTPServer(("0.0.0.0", port), handler) #Tạo server lắng nghe trên tất cả các giao diện mạng
    _, port = server.server_address #Lấy cổng thực tế (nếu port=0 thì hệ thống sẽ chọn cổng ngẫu nhiên)
    thread = threading.Thread(target=server.serve_forever, daemon=True) #Tạo luồng chạy server
    thread.start() #Bắt đầu luồng server
    link = f"http://localhost:{port}/" #Tạo link truy cập server
    print(f"\nTruy cập các đề Sudoku tại: {link}")
    if open_browser: #Mở trình duyệt nếu được yêu cầu
        try:
            webbrowser.open(link)
        except Exception:
            pass
    return server

def kiem_tra_so(board, hang, cot, so):
    """Kiểm tra xem có thể điền số vào ô không"""
    #Kiểm tra hàng và cột
    if so in board[hang]:
        return False
    for i in range(9):
        if board[i][cot] == so:
            return False

    #Kiểm tra khối 3x3
    hang_bd = (hang // 3) * 3 
    cot_bd = (cot // 3) * 3
    for i in range(3):
        for j in range(3):
            if board[hang_bd + i][cot_bd + j] == so:
                return False
    return True

def giai_sudoku(board):
    #Giải Sudoku bằng đệ quy và quay lui
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                for so in random.sample(range(1, 10), 9):
                    if kiem_tra_so(board, i, j, so):
                        board[i][j] = so              #Thử điền số vào ô này
                        if giai_sudoku(board):        #Gọi đệ quy để giải tiếp phần còn lại
                            return True               #Nếu thành công → tra ve True 
                        board[i][j] = 0               #Nếu không thành công → quay lui
                return False                          #Không có số nào hợp lệ → quay lui
    return True                                       #Không còn ô trống → Sudoku hoàn thành
def tao_sudoku_day_du(): 
    """ Tạo bảng Sudoku """
    board = [[0] * 9 for _ in range(9)]  #Tạo bảng 9x9 toàn số 0
    #Điền 3 khối chéo trước để giảm độ phức tạp
    for i in [0, 3, 6]:
        so = list(range(1, 10))                #Tạo danh sách từ 1-9
        random.shuffle(so)                     #Ngẫu nhiên
        for x in range(3):
            for y in range(3):
                board[i + x][i + y] = so.pop()         #Gán ngẫu nhiên vào khối chéo 3x3
    giai_sudoku(board)              #Gọi hàm đệ quy để hoàn thiện toàn bộ Sudoku
    return board                    #Trả về bảng Sodoku đẫ hoàn chỉnh

def tao_de_sudoku(muc_do="trung_binh"):
    """Tạo đề Sudoku (mức độ: de, trung_binh, kho)"""
    board_day_du = tao_sudoku_day_du()                  #Tạo 1 sodoku hoàn chỉnh
    de_bai = [hang.copy() for hang in board_day_du]     #Sao chép bảng để tạo đề

    #Mức độ khó quy định số ô bị xóa
    muc_do_xoa = {
        "de": (35, 40), #xóa 35-40 ô
        "trung_binh": (40, 45),   
        "kho": (46, 55)
    }

    min_xoa, max_xoa = muc_do_xoa.get(muc_do, (40, 45))   #Lấy giới hạn xóa theo mức độ
    so_xoa = random.randint(min_xoa, max_xoa)             #Số ô bị xóa thực tế
    vi_tri = [(i, j) for i in range(9) for j in range(9)] #Tạo danh sách tất cả các vị trí
    random.shuffle(vi_tri)                                #Xáo trộn thứ tự các vị trí ngẫu nhiên

#Xóa các ô theo số lượng quy định
    for i, j in vi_tri[:so_xoa]:
        de_bai[i][j] = 0        #Gán 0 để tạo ô trống
    return de_bai               #Trả về bảng Sudoku làm đề bài

if __name__ == "__main__":
    print("Đang tạo đề Sudoku...")

    valid_levels = {"de", "trung binh", "kho"}
    while True:
        muc_do = input("Nhập mức độ (de / trung binh / kho): ").strip().lower()
        if muc_do in valid_levels:
            break
        print("Mức độ không hợp lệ. Vui lòng nhập lại ('de', 'trung binh' hoặc 'kho').")

    os.makedirs("sudoku", exist_ok=True)            #Tạo thư mực 'sudoku' nếu chưa tồn tại
    bat_dau = time.perf_counter()                   #Ghi lại thời gian 

    for de in range(30):                            #Tạo 30 đề Sudoku (0-29)
        bd_de = time.perf_counter()                 #Ghi lại thời gian bắt đầu cho 1 đề ( dùng để đo thời gian tạo riêng đề đó)
        de_bai = tao_de_sudoku(muc_do)              #Sinh ra 1 đề Sudoku theo mức độ đã chọn
        tg_de = time.perf_counter() - bd_de         #Tính thời gian tạo đề

        #Lưu đề Sudoku ra file dạng text
        with open(f"sudoku/de_{de+1}.txt", "w") as f: #Mở file vban để ghi đề vào trong mục sudoku
            for hang in de_bai:           #Duyệt từng hàng(lít 9 số) của bảng đề
                """Tạo ra các chuỗi cho từng ô: nếu ô bằng 0 dùng '_' ngược lại chuyển thành chuỗi số với str(x)
                join(" ") ghép các phần từ bằng dâu cách dạng _ _ 2 _ _5 4"""
                f.write(" ".join("_" if x == 0 else str(x) for x in hang) + "\n")

        #In tiến trình ra màn hình
        print(f"Đã tạo đề {de+1:02d} (mất {tg_de:.3f} giây)")

    tong_tg = time.perf_counter() - bat_dau
    print(f"\nHoàn thành! Tổng thời gian: {tong_tg:.2f} giây")
    print("Các đề đã được lưu trong thư mục 'sudoku'")

    # Bật server HTTP tĩnh để truy cập thư mục 'sudoku' từ trình duyệt
    server = start_http_server("sudoku", open_browser=True)
    try:
        input("Nhấn Enter để dừng server và thoát...\n")
    finally:
        server.shutdown()
        server.server_close()
