c = g++ -O3 -std=c++0x -Wall 

objects = Driver.o FileHelper.o BurrowsWheelerTransform.o FerraginaManziniIndex.o
exe = bwtfm.exe

$(exe): $(objects)
	$(c) -o $(exe) $(objects)

Driver.o: Driver.cpp FileHelper.h BurrowsWheelerTransform.h FerraginaManziniIndex.h
	$(c) -c Driver.cpp -o Driver.o

FileHelper.o: FileHelper.cpp FileHelper.h
	$(c) -c FileHelper.cpp -o FileHelper.o

BurrowsWheelerTransform.o: BurrowsWheelerTransform.cpp BurrowsWheelerTransform.h FileHelper.h
	$(c) -c BurrowsWheelerTransform.cpp -o BurrowsWheelerTransform.o

FerraginaManziniIndex.o: FerraginaManziniIndex.cpp FerraginaManziniIndex.h FileHelper.h
	$(c) -c FerraginaManziniIndex.cpp -o FerraginaManziniIndex.o

.PHONY: test clean
test: $(exe)
	python3 test_search.py ./$(exe)

clean:
	rm $(objects) $(exe)
