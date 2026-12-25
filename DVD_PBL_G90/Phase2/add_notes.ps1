$notes = [ordered]@{
 'Idea: A Normal PLL' = 'A normal PLL has one loop. A phase detector compares the reference with the divided oscillator, a charge pump and loop filter make the control voltage, and the oscillator follows. The divider is inside the loop, so the noise of the detector and charge pump is multiplied by the division ratio squared. The sub-sampling PLL on the right removes the divider from the phase loop, which is why it is quieter. That is also why it needs a second loop to start.'
 'Comparison' = 'This table compares three ways of making a clock. All entries are qualitative and come from the papers we cite; we did not simulate a normal PLL. The last column is our design: the sub-sampling PLL with the frequency loop in front.'
 'Blocks in the Loop' = 'The loop has two sides. The frequency side measures the oscillator and gives our controller a code. The phase side is the sub-sampling loop and the handover controller. Our block is in the middle: the controller and the current DAC. The numbers that belong to the other teams are left out. The red dashed arrow is the phase input we propose to add.'
 'Specifications' = 'These are the targets for our block only: the current DAC and its controller. The specifications of the other teams are not listed here. The next slide shows where these numbers come from.'
 'How We Arrived at the Specs' = 'We did not pick these numbers freely; the loop fixes them. The loop capacitor and the update time with a 60 microamp step give 42 millivolts per step, which moves the oscillator by about 6 megahertz, about 1.4 codes. A gain near 1.4 settles in a few updates, so the step size and its accuracy follow from that. The window and the dead zone come from the supply and from what the phase loop can capture.'
 'How We Arrived at the Design' = 'From the step current we worked down to the transistor sizes. Sixty microamps is four fingers of fifteen. For fifteen microamps the mirror needs about 0.13 volts of overdrive and the cascode about 0.09. The square-law equation then gives the widths and lengths. Long channels on the mirrors give good matching and output resistance; short channels on the switches lose little voltage. The bias resistor started at 13 kilo-ohm from 0.2 volt over 15 microamps; we simulated it and kept 15 kilo-ohm.'
 'Phase Input to the Controller' = 'Frequency and phase are linked: frequency is how fast the phase changes. A frequency error of one code, 4.5 megahertz, moves the sampled phase by 40 degrees every reference period. Today our controller sees only frequency. The phase flag from the detector goes to the handover controller, which then switches our controller on or off. We propose to also give the controller the phase flag directly, so it can restart the correction as soon as the phase drifts out of range. This is a proposal; the Verilog does not have the port yet.'
}
$path = (Resolve-Path "$HOME\Documents\DVD_PBL\DVD_PBL_G90\Phase2\IDAC_PBL_Phase2.pptx").Path
$ppt = New-Object -ComObject PowerPoint.Application
$p = $ppt.Presentations.Open($path, $false, $false, $false)
$done = 0
foreach ($s in $p.Slides) {
  foreach ($sh in $s.Shapes) {
    if ($sh.HasTextFrame -and $notes.Contains($sh.TextFrame.TextRange.Text.Trim())) {
      $t = $sh.TextFrame.TextRange.Text.Trim()
      try { $s.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = $notes[$t]; $done++ }
      catch {
        try { $null = $p.NotesMaster.Shapes.AddPlaceholder(2) } catch {}
        try { $null = $s.NotesPage.Shapes.AddPlaceholder(2); $s.NotesPage.Shapes.Placeholders(2).TextFrame.TextRange.Text = $notes[$t]; $done++ }
        catch { "no notes box on slide $($s.SlideIndex): $_" }
      }
      break
    }
  }
}
$p.Save()
$p.Close()
$ppt.Quit()
"notes set on $done slides"
