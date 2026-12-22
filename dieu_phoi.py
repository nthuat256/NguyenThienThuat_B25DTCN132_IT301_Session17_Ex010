LABELS = ["Hỏa tốc", "Nhanh", "Tiêu chuẩn"]


def priority_rank(label):
    label = label.strip().lower()
    for i in range(len(LABELS)):
        if label == LABELS[i].lower():
            return i
    return -1


def time_to_minutes(text):
    if len(text) != 5 or text[2] != ":":
        return -1
    if not (text[:2].isascii() and text[:2].isdigit()
            and text[3:].isascii() and text[3:].isdigit()):
        return -1
    hour = int(text[:2])
    minute = int(text[3:])
    if hour > 23 or minute > 59:
        return -1
    return hour * 60 + minute


def dispatch_order(orders):
    if not orders:
        return ["Không có đơn"]

    valid = []
    skipped = []
    for code, label, time in orders:
        rank = priority_rank(label)
        if rank == -1:
            skipped.append(f"Bỏ qua {code}: mức ưu tiên '{label}' không hợp lệ")
            continue
        minutes = time_to_minutes(time)
        if minutes == -1:
            skipped.append(f"Bỏ qua {code}: giờ '{time}' không hợp lệ")
            continue
        valid.append((rank, minutes, code, time))

    # Insertion sort: chỉ dịch các đơn đứng sai vị trí.
    for i in range(1, len(valid)):
        current = valid[i]
        j = i - 1
        while j >= 0 and valid[j] > current:
            valid[j + 1] = valid[j]
            j -= 1
        valid[j + 1] = current

    result = []
    for rank, minutes, code, time in valid:
        result.append(f"{code} | {LABELS[rank]} | {time}")
    return result + skipped


if __name__ == "__main__":
    orders = [("LZ1001", "Tiêu chuẩn", "08:05"), ("LZ1002", "Nhanh", "08:20"),
              ("LZ1003", " hỏa tốc ", "08:40"), ("LZ1004", "Nhanh", "07:55"),
              ("LZ1005", "Siêu tốc", "08:00"), ("LZ1006", "Hỏa tốc", "08:40"),
              ("LZ1007", "Nhanh", "25:10"), ("LZ0999", "Hỏa tốc", "08:40")]
    for line in dispatch_order(orders):
        print(line)
    print(dispatch_order([]))
