aoc::main!();

fn preprocessing(puzzle_input: &str) -> &str {
    puzzle_input
}

fn part_1(program: &str) -> usize {
    program.chars().fold(0, |n, c| {
        n + (("roygbv".find(c).unwrap() + 5 - (n % 6)) % 6 + 1)
    })
}

fn part_2(program: &str) -> usize {
    program
        .chars()
        .sorted_by_key(|&c| "rvbgyo".find(c).unwrap())
        .fold(0, |n, c| {
            n + (("roygbv".find(c).unwrap() + 5 - (n % 6)) % 6 + 1)
        })
}
