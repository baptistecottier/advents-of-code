aoc::main!();

fn preprocessing(puzzle_input: &str) -> Vec<&str> {
    puzzle_input.lines().collect_vec()
}

fn part_1(barcodes: Vec<&str>) -> usize {
    barcodes
        .iter()
        .map(|barcode| len_instructions(barcode))
        .sum()
}

fn part_2(barcodes: Vec<&str>) -> usize {
    len_instructions(barcodes.join("").as_str())
}

fn len_instructions(barcode: &str) -> usize {
    (1..)
        .find(|n| {
            barcode
                .char_indices()
                .filter(|(_, c)| *c != '?')
                .map(|(idx, c)| (idx % n, c))
                .unique()
                .map(|(idx, _)| idx)
                .all_unique()
        })
        .unwrap()
}
