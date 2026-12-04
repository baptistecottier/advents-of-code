aoc::main!();

fn preprocessing(puzzle_input: &str) -> Vec<(isize, isize)> {
    let w = puzzle_input.find('\n').unwrap();

    puzzle_input
        .char_indices()
        .filter(|(_, c)| *c == '#')
        .map(|(n, _)| ((n % (w + 1)) as isize, (n / (w + 1)) as isize))
        .collect_vec()
}

fn part_1(points: Vec<(isize, isize)>) -> usize {
    points
        .iter()
        .tuple_combinations()
        .filter(|(&(x1, y1), &(x2, y2))| {
            y1 == y2
                && points.contains(&(x1, y1 + (x2 - x1)))
                && points.contains(&(x2, y2 + (x2 - x1)))
        })
        .count()
}

fn part_2(points: Vec<(isize, isize)>) -> usize {
    points
        .iter()
        .tuple_combinations()
        .filter(|(&(x1, y1), &(x2, y2))| {
            x1 - x2 >= 0
                && (x1 - x2 != 0 || y2 - y1 >= 0)
                && points.contains(&(x1 + y2 - y1, y1 + x1 - x2))
                && points.contains(&(x2 + y2 - y1, y2 + x1 - x2))
        })
        .count()
}
