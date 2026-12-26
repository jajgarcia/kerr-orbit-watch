#!/usr/bin/env bash
# Stand-alone Linux build, without an XSPEC installation. Only C++ type aliases are needed.
set -euo pipefail
: "${RELXILL_SRC:?Provide path to thdauser/relxill @ b7376f3fa13430d91bf903f1766b534c5294afc8. Use a fresh, expendable source copy.}"
dir=$(cd "$RELXILL_SRC/src" && pwd)
work="$PWD"
cd "$dir"
cat modelfiles/lmodel_relxill_{public,devel}.dat > lmodel_relxill.dat
python3 create_wrapper_xspec.py "$dir/lmodel_relxill.dat" "$dir/xspec_wrapper_lmodels.cpp" > "$work/wrapper.log"
cd "$work"
sed -e 's/@PROJECT_NAME@/relxill/g' -e 's/@PROJECT_VERSION@/2.10.1/g' -e 's/@PROJECT_VERSION_MAJOR@/2/g' -e 's/@PROJECT_VERSION_MINOR@/10/g' -e 's/@PROJECT_VERSION_PATCH@/1/g' "$dir/config.h.in" > config.h
printf '%s\n' '#pragma once' '#include <valarray>' '#include <string>' 'using std::string;' 'using Real = double;' 'using RealArray = std::valarray<double>;' > xsTypes.h
printf '%s\n' '#include <fitsio.h>' > cfitsio.h
export dir
compile_unit(){
 local a=$1 cc
 if [[ "$a" = *.cpp ]]; then cc="g++ -std=c++17";else cc="gcc -std=gnu99";fi
 $cc -O2 -fPIC -DRELXILL_SOURCE_DIR="\"$dir/..\"" -I. -I"$dir" -c "$a" -o "$(basename "${a%.*}").o"
}
export -f compile_unit
find "$dir" -maxdepth 1 \( -name '*.c' -o -name '*.cpp' \) ! -name 'test_sta.cpp' -print0 | xargs -0 -n1 -P 5 bash -c 'compile_unit "$1"' _
g++ -shared -o liborbit_rel.so *.o -Wl,--no-undefined -l:libcfitsio.so.10 -l:libfftw3.so.3 -lm
