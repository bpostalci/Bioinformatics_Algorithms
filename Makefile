programs = bloom_filter \
	burrows_wheeler_transform_and_ferragina_manzini_index \
	exact_pattern_matching_algorithms \
	guide_tree_construction \
	sequence_alignment \
	sequence_to_profile_alignment

.PHONY: all test clean $(programs)

all: $(programs)

$(programs):
	$(MAKE) -C $@

test: all
	python3 tests/run_tests.py

clean:
	for p in $(programs); do $(MAKE) -C $$p clean || exit 1; done
