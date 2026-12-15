import os


def cover(n, adj):
    full = (1 << n) - 1
    memo = {0: 0}
    # Greedily choose a minimum-degree vertex for an initial feasible set.
    greedy_mask = full
    initial = 0
    while greedy_mask:
        scan = greedy_mask
        choice, degree = 0, n + 1
        while scan:
            bit = scan & -scan
            v = bit.bit_length() - 1
            d = (adj[v] & greedy_mask).bit_count()
            if d < degree:
                choice, degree = v, d
            scan ^= bit
        initial += 1
        greedy_mask &= ~((1 << choice) | adj[choice])

    def independent(mask):
        cached = memo.get(mask)
        if cached is not None:
            return cached
        original = mask
        taken = 0
        while mask:
            scan = mask
            best = -1
            maxdeg = -1
            reduced = False
            while scan:
                bit = scan & -scan
                v = bit.bit_length() - 1
                degree = (adj[v] & mask).bit_count()
                if degree <= 1:
                    taken += 1
                    mask &= ~(bit | adj[v])
                    reduced = True
                    break
                if degree > maxdeg:
                    best, maxdeg = v, degree
                scan ^= bit
            if not reduced:
                break
        if not mask:
            memo[original] = taken
            return taken
        # Components can be solved independently.
        component = mask & -mask
        frontier = component
        while frontier:
            neighbors = 0
            while frontier:
                bit = frontier & -frontier
                frontier ^= bit
                neighbors |= adj[bit.bit_length() - 1]
            frontier = neighbors & mask & ~component
            component |= frontier
        if component != mask:
            result = taken + independent(component) + independent(mask ^ component)
        else:
            bit = 1 << best
            remaining = mask & ~(bit | adj[best])
            value = independent(mask ^ bit)
            if original == full:
                value = max(value, initial - taken)
            # Partition the other branch into cliques; each contributes at most one.
            left = remaining
            bound = 1
            while left and bound <= value:
                bound += 1
                candidates = left
                while candidates:
                    b = candidates & -candidates
                    left ^= b
                    candidates &= left & adj[b.bit_length() - 1]
            if bound > value:
                value = max(value, 1 + independent(remaining))
            result = taken + value
        memo[original] = result
        return result

    return n - independent(full)


def main():
    input_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(input_dir)[0]
    with open(os.path.join(input_dir, name), 'rb') as f:
        values = iter(map(int, f.read().split()))
        count = next(values)
        answers = []
        for _ in range(count):
            n, m = next(values), next(values)
            adj = [0] * n
            for _ in range(m):
                u, v = next(values), next(values)
                adj[u] |= 1 << v
                adj[v] |= 1 << u
            answers.append(str(cover(n, adj)))
    with open(os.path.join(output_dir, name[:-3] + '.out'), 'w') as f:
        f.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
