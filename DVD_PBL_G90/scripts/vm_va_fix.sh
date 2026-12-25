# This VM is 32-bit but its Cadence Perl is 64-bit, so Verilog-A cannot compile. Build a shadow copy of the
# MMSIM tree out of links, in RAM, with the system Perl in that one place. Nothing in the installation changes.
real=/home/buet/cadence/MMSIM121
m=/dev/shm/dvd_pbl_g90/mm
rm -rf $m; mkdir -p $m/tools.lnx86/perl/bin
for f in $real/*; do [ "$(basename $f)" = tools.lnx86 -o "$(basename $f)" = tools ] || ln -s $f $m/; done
for f in $real/tools.lnx86/*; do [ "$(basename $f)" = perl ] || ln -s $f $m/tools.lnx86/; done
ln -s /usr/bin/perl $m/tools.lnx86/perl/bin/perl
ln -s tools.lnx86 $m/tools
# same for the C compiler: use the 32-bit gcc that ships with Incisive
g=$real/tools.lnx86/cdsgcc
rm $m/tools.lnx86/cdsgcc; mkdir -p $m/tools.lnx86/cdsgcc/gcc/4.4
for f in $g/*; do [ "$(basename $f)" = gcc ] || ln -s $f $m/tools.lnx86/cdsgcc/; done
for f in $g/gcc/*; do [ "$(basename $f)" = 4.4 ] || ln -s $f $m/tools.lnx86/cdsgcc/gcc/; done
for f in $g/gcc/4.4/*; do [ "$(basename $f)" = install ] || ln -s $f $m/tools.lnx86/cdsgcc/gcc/4.4/; done
ln -s /home/buet/cadence/installs/INCISIV102/tools.lnx86/systemc/gcc/4.4/install $m/tools.lnx86/cdsgcc/gcc/4.4/install
# the VM has no libc development files, so link the model library without them (symbols resolve at load)
rm $m/tools.lnx86/cdsgcc/gcc/4.4/bin; mkdir $m/tools.lnx86/cdsgcc/gcc/4.4/bin
mkdir -p $m/inc/gnu; : > $m/inc/gnu/stubs-32.h      # only the 64-bit one is installed; it may be empty
cat > $m/tools.lnx86/cdsgcc/gcc/4.4/bin/gcc <<'W'
#!/bin/sh
G=/home/buet/cadence/installs/INCISIV102/tools.lnx86/systemc/gcc/4.4/install/bin/gcc
case " $* " in *" -shared "*) exec $G "$@" -nostartfiles -nodefaultlibs ;; esac
exec $G -I/dev/shm/dvd_pbl_g90/mm/inc "$@"
W
chmod +x $m/tools.lnx86/cdsgcc/gcc/4.4/bin/gcc
source ~/.bashrc >/dev/null 2>&1
cd /dev/shm/dvd_pbl_g90/dbg && rm -rf t.ahdlSimDB
$m/tools/bin/spectre t.scs > o.txt 2>&1
tail -3 o.txt
find . -name ahdlcmi.out | xargs grep -iE "error|perl|rule" | head
