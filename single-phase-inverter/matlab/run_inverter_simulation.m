%RUN_INVERTER_SIMULATION  Builds, runs and exports the inverter leg model.
% Needs MATLAB + Simulink only (tested in R2026b). No Simscape or other toolboxes.
% Usage: open this folder in MATLAB, then type the file name without .m
% Output is written to ./results : model diagram, waveforms and results_inverter.txt
clear; close all; clc;
if ~exist('results','dir'), mkdir('results'); end
diary off; logf = fullfile('results','results_inverter.txt');
if exist(logf,'file'), delete(logf); end
diary(logf); fprintf('ELC simulation results (MATLAB %s)\n', version);

%% ---------------- Model 1 : single-phase half-bridge inverter ----------------
P.VDC = 50; P.f0 = 50; P.fc = 10e3; P.m = 0.8;
P.R = 10; P.L = 20e-3;                 % assumed test load (series R-L)
mdl = new_model('elc_inverter', 0.1, 1e-6);
add(mdl,'simulink/Sources/Sine Wave','Reference', [30 40 70 70], ...
    'Amplitude',num2str(P.m),'Frequency',num2str(2*pi*P.f0),'SampleTime','0');
add(mdl,'simulink/Sources/Repeating Sequence','Carrier', [30 110 70 140], ...
    'rep_seq_t',mat2str([0 0.5 1]/P.fc),'rep_seq_y','[-1 1 -1]');
add(mdl,'simulink/Logic and Bit Operations/Relational Operator','Comparator',[130 65 170 115],'Operator','>=');
add(mdl,'simulink/Signal Attributes/Data Type Conversion','ToDouble',[200 75 240 105],'OutDataTypeStr','double');
add(mdl,'simulink/Math Operations/Gain','DC_bus_50V',[270 72 320 108],'Gain',num2str(P.VDC));
add(mdl,'simulink/Sources/Constant','Midpoint_25V',[270 140 320 170],'Value',num2str(P.VDC/2));
add(mdl,'simulink/Math Operations/Sum','Leg_voltage',[360 80 380 100],'Inputs','+-');
add(mdl,'simulink/Continuous/Transfer Fcn','RL_load',[430 70 510 110], ...
    'Numerator','1','Denominator',mat2str([P.L P.R]));
tows(mdl,'pwm',[270 10 330 40]); tows(mdl,'vout',[430 140 490 170]); tows(mdl,'iload',[550 75 610 105]);
wire(mdl,'Reference/1','Comparator/1'); wire(mdl,'Carrier/1','Comparator/2');
wire(mdl,'Comparator/1','ToDouble/1'); wire(mdl,'ToDouble/1','DC_bus_50V/1');
wire(mdl,'ToDouble/1','pwm/1'); wire(mdl,'DC_bus_50V/1','Leg_voltage/1');
wire(mdl,'Midpoint_25V/1','Leg_voltage/2'); wire(mdl,'Leg_voltage/1','RL_load/1');
wire(mdl,'Leg_voltage/1','vout/1'); wire(mdl,'RL_load/1','iload/1');
export_model(mdl,'01_inverter_model');
out = sim(mdl,'ReturnWorkspaceOutputs','on');
pwm = out.get('pwm'); v = out.get('vout'); i = out.get('iload');

fig = figure('Color','w','Position',[100 100 1000 750]);
subplot(3,1,1); stairs(pwm.Time*1e3, pwm.Data); xlim([60 100]); ylim([-0.2 1.2]); ylabel('PWM'); grid on; title('Inverter: SPWM gate signal');
subplot(3,1,2); stairs(v.Time*1e3, v.Data); xlim([60 100]); ylabel('v_{out} (V)'); grid on; title('Leg output voltage');
subplot(3,1,3); plot(i.Time*1e3, i.Data); xlim([60 100]); ylabel('i_{load} (A)'); xlabel('time (ms)'); grid on; title('Load current');
save_fig(fig,'02_inverter_waveforms');

[V1,Vrms]   = fundamental(v, P.f0, 4);
[I1,Irms]   = fundamental(i, P.f0, 4);
fprintf('\nINVERTER (VDC=%g V, m=%g, fc=%g kHz, R=%g ohm, L=%g mH)\n',P.VDC,P.m,P.fc/1e3,P.R,P.L*1e3);
fprintf('  Output fundamental : %.2f V peak (theory %.2f)\n', V1, P.m*P.VDC/2);
fprintf('  Output total RMS   : %.2f V\n', Vrms);
fprintf('  Load fundamental   : %.3f A peak\n', I1);
fprintf('  Load current THD   : %.2f %%\n', 100*sqrt(max(Irms^2/(I1^2/2)-1,0)));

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
