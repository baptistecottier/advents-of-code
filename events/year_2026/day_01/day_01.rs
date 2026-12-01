aoc::main!();

fn preprocessing(puzzle_input: &str) -> Vec<usize> {
    puzzle_input
        .lines()
        .map(|n| n.parse::<usize>().unwrap())
        .counts()
        .iter()
        .sorted_by_key(|(_, &n)| n)
        .map(|(&id, _)| id)
        .collect()
}

fn part_1(numbers: Vec<usize>) -> usize {
    numbers.iter().rev().take(3).product()
}

fn part_2(numbers: Vec<usize>) -> usize {
    numbers.iter().take(3).product()
}
