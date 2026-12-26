%RUN_AMPLIFIER_SIMULATION  Builds, runs and exports the class-D amplifier model.
% Needs MATLAB + Simulink only (tested in R2026b). No Simscape or other toolboxes.
% Usage: open this folder in MATLAB, then type the file name without .m
% Output is written to ./results : model diagram, waveforms and results_amplifier.txt
clear; close all; clc;
if ~exist('results','dir'), mkdir('results'); end
diary off; logf = fullfile('results','results_amplifier.txt');
if exist(logf,'file'), delete(logf); end
diary(logf); fprintf('ELC simulation results (MATLAB %s)\n', version);

%% ---------------- Model 2 : switch-mode (class-D) amplifier ------------------
A.VDC = 50; A.fc = 200e3; A.f0 = 1e3; A.vin = 0.4; A.G = 1 + 40/10; A.tri = 2.5;
A.hys = 0.1; A.L = 22e-6; A.C = 2.2e-6; A.Cc = 2200e-6; A.R = 4;
num = [A.R*A.Cc 0];
den = [A.L*A.C*A.R*A.Cc, A.L*(A.C+A.Cc), A.R*A.Cc, 1];
mdl = new_model('elc_classd', 5e-3, 2e-8);
add(mdl,'simulink/Sources/Sine Wave','Audio_in',[30 40 70 70], ...
    'Amplitude',num2str(A.vin),'Frequency',num2str(2*pi*A.f0),'SampleTime','0');
add(mdl,'simulink/Math Operations/Gain','TL082_gain',[100 38 150 72],'Gain',num2str(A.G));
add(mdl,'simulink/Sources/Repeating Sequence','Carrier_200kHz',[100 110 140 140], ...
    'rep_seq_t',mat2str([0 0.5 1]/A.fc),'rep_seq_y',mat2str([-A.tri A.tri -A.tri]));
% As wired on the LM319: carrier on +IN, reference on -IN (inverting modulator)
add(mdl,'simulink/Math Operations/Sum','Tri_minus_Ref',[190 75 210 95],'Inputs','-+');
add(mdl,'simulink/Discontinuities/Relay','LM319_hysteresis',[240 68 290 102], ...
    'OnSwitchValue',num2str(A.hys/2),'OffSwitchValue',num2str(-A.hys/2), ...
    'OnOutputValue','1','OffOutputValue','0');
add(mdl,'simulink/Math Operations/Gain','DC_bus_50V',[320 68 370 102],'Gain',num2str(A.VDC));
add(mdl,'simulink/Sources/Constant','Half_bus',[320 140 370 170],'Value',num2str(A.VDC/2));
add(mdl,'simulink/Math Operations/Sum','Remove_DC',[405 75 425 95],'Inputs','+-');
add(mdl,'simulink/Continuous/Transfer Fcn','LC_Cc_Speaker',[470 65 610 105], ...
    'Numerator',mat2str(num),'Denominator',mat2str(den));
tows(mdl,'vref',[190 10 250 40]); tows(mdl,'vtri',[190 140 250 170]);
tows(mdl,'pwm',[320 10 380 40]);  tows(mdl,'vspk',[650 70 710 100]);
wire(mdl,'Audio_in/1','TL082_gain/1'); wire(mdl,'TL082_gain/1','Tri_minus_Ref/1');
wire(mdl,'Carrier_200kHz/1','Tri_minus_Ref/2'); wire(mdl,'Tri_minus_Ref/1','LM319_hysteresis/1');
wire(mdl,'LM319_hysteresis/1','DC_bus_50V/1'); wire(mdl,'LM319_hysteresis/1','pwm/1');
wire(mdl,'DC_bus_50V/1','Remove_DC/1'); wire(mdl,'Half_bus/1','Remove_DC/2');
wire(mdl,'Remove_DC/1','LC_Cc_Speaker/1'); wire(mdl,'LC_Cc_Speaker/1','vspk/1');
wire(mdl,'TL082_gain/1','vref/1'); wire(mdl,'Carrier_200kHz/1','vtri/1');
export_model(mdl,'03_amplifier_model');
out = sim(mdl,'ReturnWorkspaceOutputs','on');
vref = out.get('vref'); vtri = out.get('vtri'); pwm = out.get('pwm'); vs = out.get('vspk');

fig = figure('Color','w','Position',[100 100 1000 750]);
subplot(3,1,1); plot(vtri.Time*1e6, vtri.Data, vref.Time*1e6, vref.Data,'LineWidth',1); xlim([4200 4260]); grid on; ylabel('V'); legend('carrier','v_{ref}'); title('Carrier and reference (zoom)');
subplot(3,1,2); stairs(pwm.Time*1e6, pwm.Data); xlim([4200 4260]); ylim([-0.2 1.2]); grid on; ylabel('PWM'); xlabel('time (\mus)'); title('Comparator output (zoom)');
subplot(3,1,3); plot(vs.Time*1e3, vs.Data); xlim([2 5]); grid on; ylabel('v_{spk} (V)'); xlabel('time (ms)'); title('Speaker voltage, 1 kHz input');
save_fig(fig,'04_amplifier_waveforms');

[Vs1,~] = fundamental(vs, A.f0, 3);
fprintf('\nAMPLIFIER (VDC=%g V, fc=%g kHz, 1 kHz, %g V peak input, R=%g ohm)\n',A.VDC,A.fc/1e3,A.vin,A.R);
fprintf('  Speaker fundamental : %.2f V peak\n', Vs1);
fprintf('  Output power (1 kHz): %.1f W\n', Vs1^2/2/A.R);
fprintf('  Voltage gain        : %.1f V/V (theory about %.0f)\n', Vs1/A.vin, A.G*A.VDC/(2*A.tri));
fprintf('  Note: ideal switches, no dead time, no MOSFET resistance.\n');

%% ---------------- Filter frequency response ----------------------------------
f = logspace(0,6,2000); s = 1j*2*pi*f;
fig = figure('Color','w','Position',[100 100 900 420]);
for k = [4 6]
    H = polyval([k*A.Cc 0],s) ./ polyval([A.L*A.C*k*A.Cc, A.L*(A.C+A.Cc), k*A.Cc, 1],s);
    semilogx(f, 20*log10(abs(H)),'LineWidth',1.2); hold on;
end
grid on; ylim([-40 10]); xlabel('Frequency (Hz)'); ylabel('Gain (dB)'); legend('4 \Omega','6 \Omega'); title('Output filter response');
save_fig(fig,'05_filter_response');
diary off;
fprintf('\nDone.\n');

%% ---------------- helper functions ------------------------------------------
function mdl = new_model(mdl, tstop, maxstep)
    if bdIsLoaded(mdl), close_system(mdl,0); end
    load_system('simulink'); new_system(mdl); open_system(mdl);
    set_param(mdl,'StopTime',num2str(tstop),'Solver','ode45','MaxStep',num2str(maxstep));
end
function add(mdl, lib, name, pos, varargin)
    add_block(lib,[mdl '/' name],'Position',pos,varargin{:});
end
function tows(mdl, var, pos)
    add(mdl,'simulink/Sinks/To Workspace',var,pos,'VariableName',var,'SaveFormat','Timeseries');
end
function wire(mdl, a, b)
    add_line(mdl,a,b,'autorouting','on');
end
function export_model(mdl, name)
    set_param(mdl,'ZoomFactor','FitSystem');
    print(['-s' mdl],'-dpng','-r200',fullfile('results',[name '.png']));
    save_system(mdl, fullfile(pwd,[mdl '.slx']));
end
function save_fig(fig, name)
    print(fig,'-dpng','-r200',fullfile('results',[name '.png']));
end
function [A1, rmsv] = fundamental(ts, f0, ncyc)
    % fundamental peak amplitude and total RMS over the last ncyc cycles
    t1 = ts.Time(end); t0 = t1 - ncyc/f0; N = 2^19;
    t = t0 + (0:N-1)'*(t1-t0)/N;
    [tu,iu] = unique(ts.Time); d = double(squeeze(ts.Data));
    x = interp1(tu, d(iu), t, 'linear');
    A1 = 2*abs(mean(x.*exp(-1j*2*pi*f0*t)));
    rmsv = sqrt(mean(x.^2));
end
