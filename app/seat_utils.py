from typing import List, Tuple

def compute_three_columns(seats_in_row: int) -> List[Tuple[int, int]]:
    base = seats_in_row // 3
    rem = seats_in_row % 3
    sizes = [base + (1 if i < rem else 0) for i in range(3)]
    columns = []
    start = 1
    for size in sizes:
        end = start + size - 1
        columns.append((start, end))
        start = end + 1
    return columns

def aisle_seat_positions(seats_in_row: int) -> List[int]:
    cols = compute_three_columns(seats_in_row)
    aisle = []
    for start, end in cols:
        aisle.append(start)
        if end != start:
            aisle.append(end)
    return sorted(list(set(aisle)))
