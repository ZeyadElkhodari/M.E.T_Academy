function VoiceDSP_MATLAB
% VOICEDSP_MATLAB
% Course-aligned DSP project:
% Voice Equalizer & Audio Noise Cancellation System
%
% Topics demonstrated:
% Sampling / Nyquist / aliasing, ADC quantization, FFT spectrum,
% Butterworth low-pass filtering, spectral subtraction, moving average,
% SNR, discrete sequences, impulse response and convolution.
%
% Run: VoiceDSP_MATLAB
%
% Recommended: MATLAB with Signal Processing Toolbox (butter, filtfilt).
% Core FFT, quantization, convolution and spectral subtraction are implemented
% directly in MATLAB.

    % -------------------- State --------------------
    xClean = [];
    xNoisy = [];
    xCurrent = [];
    yProcessed = [];
    Fs = 44100;
    audioName = 'No audio loaded';
    audioPlayer = [];

    % -------------------- Main window --------------------
    fig = figure('Name','Voice DSP Studio - Course Aligned MATLAB Project', ...
        'NumberTitle','off','Color',[0.94 0.96 0.97], ...
        'MenuBar','none','ToolBar','none','Position',[50 45 1370 850], ...
        'Resize','on','CloseRequestFcn',@closeApp);

    uicontrol(fig,'Style','text','String','VOICE DSP STUDIO', ...
        'FontSize',20,'FontWeight','bold','ForegroundColor',[0.07 0.20 0.31], ...
        'BackgroundColor',[0.94 0.96 0.97], ...
        'HorizontalAlignment','left','Position',[25 805 600 30]);
    uicontrol(fig,'Style','text','String', ...
        'Digital Signal Processing | Sampling | Quantization | FFT | Filtering | Noise Reduction | SNR', ...
        'FontSize',10,'ForegroundColor',[0.30 0.38 0.44], ...
        'BackgroundColor',[0.94 0.96 0.97], ...
        'HorizontalAlignment','left','Position',[27 782 1000 18]);

    % -------------------- Audio source --------------------
    src = uipanel(fig,'Title','Audio Source','FontWeight','bold', ...
        'BackgroundColor',[0.985 0.99 0.995],'Position',[0.015 0.875 0.97 0.075]);
    addButton(src,'Load WAV',[0.01 0.15 0.105 0.70],@loadAudio);
    addButton(src,'Record 5 sec',[0.125 0.15 0.115 0.70],@recordAudio);
    addButton(src,'Add Test Noise',[0.25 0.15 0.12 0.70],@addTestNoise);
    addButton(src,'Play Input',[0.38 0.15 0.105 0.70],@playInput);
    addButton(src,'Play Output',[0.495 0.15 0.11 0.70],@playOutput);
    addButton(src,'Save Output',[0.615 0.15 0.105 0.70],@saveOutput);
    status = uicontrol(src,'Style','text','String',audioName, ...
        'Units','normalized','Position',[0.735 0.12 0.255 0.76], ...
        'BackgroundColor',[0.985 0.99 0.995],'ForegroundColor',[0.20 0.28 0.34], ...
        'HorizontalAlignment','left','FontSize',8);

    % -------------------- Left control panel --------------------
    panel = uipanel(fig,'Title','DSP Operations (based on course lectures)', ...
        'FontWeight','bold','BackgroundColor',[0.985 0.99 0.995], ...
        'Position',[0.015 0.075 0.275 0.78]);

    % Sampling
    section(panel,'SAMPLING & NYQUIST',[0.04 0.925 0.92 0.045]);
    addText(panel,'Current sampling rate:',[0.04 0.88 0.55 0.035]);
    fsValue = uicontrol(panel,'Style','text','String','-- Hz','Units','normalized', ...
        'Position',[0.60 0.88 0.34 0.04],'BackgroundColor',[0.985 0.99 0.995], ...
        'FontWeight','bold','ForegroundColor',[0.08 0.30 0.22]);
    addText(panel,'Nyquist frequency:',[0.04 0.835 0.55 0.035]);
    nyqValue = uicontrol(panel,'Style','text','String','-- Hz','Units','normalized', ...
        'Position',[0.60 0.835 0.34 0.04],'BackgroundColor',[0.985 0.99 0.995], ...
        'FontWeight','bold','ForegroundColor',[0.08 0.30 0.22]);
    addButton(panel,'Sampling / Aliasing Demo',[0.04 0.785 0.92 0.045],@samplingDemo);

    % Quantization
    section(panel,'ADC QUANTIZATION',[0.04 0.715 0.92 0.045]);
    addText(panel,'Number of bits (m):',[0.04 0.675 0.56 0.035]);
    bitsEdit = addEdit(panel,'8',[0.66 0.675 0.28 0.045]);
    addText(panel,'Minimum amplitude:',[0.04 0.63 0.56 0.035]);
    xminEdit = addEdit(panel,'-1',[0.66 0.63 0.28 0.045]);
    addText(panel,'Maximum amplitude:',[0.04 0.585 0.56 0.035]);
    xmaxEdit = addEdit(panel,'1',[0.66 0.585 0.28 0.045]);
    addButton(panel,'Apply ADC Quantization',[0.04 0.535 0.92 0.045],@applyQuantization);
    quantInfo = addText(panel,'L = --   |   Delta = --   |   Error RMS = --', ...
        [0.04 0.495 0.92 0.035]);

    % FFT
    section(panel,'FREQUENCY ANALYSIS',[0.04 0.435 0.92 0.045]);
    addButton(panel,'Calculate / Display FFT',[0.04 0.385 0.92 0.045],@updatePlots);

    % Butterworth
    section(panel,'BUTTERWORTH LOW-PASS FILTER',[0.04 0.315 0.92 0.045]);
    addText(panel,'Cutoff frequency (Hz):',[0.04 0.275 0.56 0.035]);
    cutoffEdit = addEdit(panel,'3400',[0.66 0.275 0.28 0.045]);
    addText(panel,'Filter order:',[0.04 0.23 0.56 0.035]);
    orderEdit = addEdit(panel,'2',[0.66 0.23 0.28 0.045]);
    addButton(panel,'Apply Butterworth LPF',[0.04 0.18 0.92 0.045],@applyLowpass);

    % Denoising
    section(panel,'NOISE REDUCTION & SNR',[0.04 0.12 0.92 0.045]);
    denoisePopup = uicontrol(panel,'Style','popupmenu', ...
        'String',{'Spectral Subtraction','Moving Average'}, ...
        'Units','normalized','Position',[0.04 0.075 0.92 0.04], ...
        'BackgroundColor','white');
    addButton(panel,'Apply Noise Reduction',[0.04 0.015 0.92 0.045],@applyDenoising);

    % -------------------- Plot area --------------------
    axTime = axes('Parent',fig,'Position',[0.34 0.56 0.63 0.30]);
    title(axTime,'Time Domain: Input and Processed Signal');
    xlabel(axTime,'Time (seconds)'); ylabel(axTime,'Amplitude'); grid(axTime,'on');

    axFFT = axes('Parent',fig,'Position',[0.34 0.17 0.63 0.29]);
    title(axFFT,'Frequency Domain: FFT Magnitude Spectrum');
    xlabel(axFFT,'Frequency (Hz)'); ylabel(axFFT,'Magnitude (dB)'); grid(axFFT,'on');

    % Result / theory strip
    infoPanel = uipanel(fig,'Title','DSP Results & Course Concepts', ...
        'FontWeight','bold','BackgroundColor',[0.985 0.99 0.995], ...
        'Position',[0.31 0.055 0.67 0.085]);
    resultText = uicontrol(infoPanel,'Style','text', ...
        'String','Load a WAV file or record audio to begin. Add Test Noise creates a known clean reference for valid SNR comparison.', ...
        'Units','normalized','Position',[0.015 0.08 0.97 0.82], ...
        'BackgroundColor',[0.985 0.99 0.995],'ForegroundColor',[0.20 0.28 0.34], ...
        'HorizontalAlignment','left','FontSize',9);

    % LTI / convolution panel button
    addButton(fig,'LTI & Convolution Demonstration', ...
        [0.34 0.485 0.28 0.045],@ltiDemo);
    addButton(fig,'Reset Processed Signal', ...
        [0.65 0.485 0.20 0.045],@resetSignal);
    addButton(fig,'Calculate SNR', ...
        [0.87 0.485 0.10 0.045],@calculateSNR);

    updateSamplingLabels();

    % ==================== UI helper functions ====================
    function addButton(parent,label,pos,cb)
        uicontrol(parent,'Style','pushbutton','String',label, ...
            'Units','normalized','Position',pos,'FontWeight','bold', ...
            'Callback',cb,'BackgroundColor',[0.88 0.93 0.90]);
    end

    function h = addText(parent,label,pos)
        h = uicontrol(parent,'Style','text','String',label, ...
            'Units','normalized','Position',pos,'HorizontalAlignment','left', ...
            'BackgroundColor',[0.985 0.99 0.995],'ForegroundColor',[0.20 0.28 0.34], ...
            'FontSize',8);
    end

    function h = addEdit(parent,value,pos)
        h = uicontrol(parent,'Style','edit','String',value, ...
            'Units','normalized','Position',pos,'BackgroundColor','white');
    end

    function section(parent,label,pos)
        uicontrol(parent,'Style','text','String',label, ...
            'Units','normalized','Position',pos,'FontWeight','bold', ...
            'HorizontalAlignment','left','BackgroundColor',[0.985 0.99 0.995], ...
            'ForegroundColor',[0.08 0.35 0.25],'FontSize',9);
    end

    % ==================== Audio input ====================
    function loadAudio(~,~)
        [file,path] = uigetfile({'*.wav','WAV audio (*.wav)'},'Select speech recording');
        if isequal(file,0), return; end
        try
            [a,fs] = audioread(fullfile(path,file));
            if size(a,2) > 1
                a = mean(a,2); % mono conversion
            end
            Fs = fs;
            xClean = normalizeAudio(a(:));
            xNoisy = xClean;
            xCurrent = xNoisy;
            yProcessed = xCurrent;
            audioName = file;
            setStatus();
            updateSamplingLabels();
            updatePlots();
            setResult('Audio loaded. The signal is represented as a discrete-time sequence x[n].');
        catch ME
            errordlg(ME.message,'Audio Input Error');
        end
    end

    function recordAudio(~,~)
        try
            set(status,'String','Recording 5 seconds...');
            drawnow;
            rec = audiorecorder(Fs,16,1);
            recordblocking(rec,5);
            a = getaudiodata(rec,'double');
            xClean = normalizeAudio(a(:));
            xNoisy = xClean;
            xCurrent = xNoisy;
            yProcessed = xCurrent;
            audioName = 'Microphone recording';
            setStatus();
            updateSamplingLabels();
            updatePlots();
            setResult('Microphone signal acquired and converted into discrete-time samples.');
        catch ME
            errordlg(['Recording failed: ' ME.message],'Microphone Error');
            setStatus();
        end
    end

    function addTestNoise(~,~)
        if ~hasAudio(), return; end
        answer = inputdlg('Enter desired input SNR in dB (example: 10):', ...
            'Add controlled white noise',1,{'10'});
        if isempty(answer), return; end
        targetSNR = str2double(answer{1});
        if ~isfinite(targetSNR)
            errordlg('Enter a valid numeric SNR value.'); return;
        end
        sigPower = mean(xClean.^2);
        noisePower = sigPower/(10^(targetSNR/10));
        rng('default');
        noise = sqrt(noisePower)*randn(size(xClean));
        xNoisy = xClean + noise;
        xCurrent = xNoisy;
        yProcessed = xCurrent;
        setStatus('Controlled white noise added');
        updatePlots();
        setResult(sprintf('Known clean reference retained. Input SNR = %.2f dB. This enables a valid before/after SNR measurement.', ...
            snrValue(xClean,xNoisy)));
    end

    function ok = hasAudio()
        ok = ~isempty(xCurrent);
        if ~ok, warndlg('Load a WAV file or record audio first.','No Audio'); end
    end

    % ==================== Sampling / aliasing ====================
    function samplingDemo(~,~)
        % Demonstrates the sampling theorem with a 1 kHz + 3.5 kHz signal.
        t = 0:1/48000:0.01;
        f1 = 1000; f2 = 3500;
        xa = sin(2*pi*f1*t) + 0.6*sin(2*pi*f2*t);
        fsGood = 12000;
        fsLow = 5000;
        tg = 0:1/fsGood:0.01;
        tl = 0:1/fsLow:0.01;
        xg = sin(2*pi*f1*tg) + 0.6*sin(2*pi*f2*tg);
        xl = sin(2*pi*f1*tl) + 0.6*sin(2*pi*f2*tl);
        d = figure('Name','Sampling Theorem and Aliasing Demonstration', ...
            'Color','w','Position',[180 150 1000 620]);
        subplot(2,1,1);
        plot(t*1000,xa,'Color',[0.65 0.65 0.65]); hold on;
        stem(tg*1000,xg,'filled','MarkerSize',3);
        title('Sampling at 12 kHz: Nyquist frequency = 6 kHz (both components below Nyquist)');
        xlabel('Time (ms)'); ylabel('Amplitude'); grid on;
        legend('Continuous reference','Samples');
        subplot(2,1,2);
        plot(t*1000,xa,'Color',[0.65 0.65 0.65]); hold on;
        stem(tl*1000,xl,'filled','MarkerSize',3);
        title('Sampling at 5 kHz: Nyquist frequency = 2.5 kHz (3.5 kHz component aliases)');
        xlabel('Time (ms)'); ylabel('Amplitude'); grid on;
        legend('Continuous reference','Samples');
        setResult('Sampling theorem: fs must be at least twice the highest signal frequency. An anti-aliasing low-pass filter limits frequencies before ADC.');
    end

    % ==================== ADC quantization ====================
    function applyQuantization(~,~)
        if ~hasAudio(), return; end
        m = str2double(get(bitsEdit,'String'));
        xmin = str2double(get(xminEdit,'String'));
        xmax = str2double(get(xmaxEdit,'String'));
        if ~isfinite(m) || m < 1 || m > 16 || fix(m) ~= m || ...
                ~isfinite(xmin) || ~isfinite(xmax) || xmax <= xmin
            errordlg('Use integer m from 1 to 16 and ensure xmax > xmin.','ADC Parameters'); return;
        end
        L = 2^m;
        Delta = (xmax-xmin)/L;
        clipped = min(max(xCurrent,xmin),xmax);
        index = floor((clipped-xmin)/Delta);
        index = min(max(index,0),L-1);
        y = xmin + (index+0.5)*Delta;
        yProcessed = y(:);
        e = xCurrent-yProcessed;
        set(quantInfo,'String',sprintf('L = %d   |   Delta = %.6g   |   Error RMS = %.6g',L,Delta,sqrt(mean(e.^2))));
        setStatus(sprintf('%d-bit quantization applied',m));
        updatePlots();
        setResult(sprintf('ADC: L = 2^m = %d levels; resolution Delta = (xmax - xmin)/L = %.6g. RMS quantization error = %.6g.', ...
            L,Delta,sqrt(mean(e.^2))));
    end

    % ==================== FFT ====================
    function updatePlots(~,~)
        if isempty(xCurrent), return; end
        if isempty(yProcessed), yProcessed=xCurrent; end
        n = min(length(xCurrent),round(4*Fs));
        t = (0:n-1)/Fs;
        cla(axTime);
        plot(axTime,t,xCurrent(1:n),'Color',[0.15 0.43 0.68],'LineWidth',0.8); hold(axTime,'on');
        plot(axTime,t,yProcessed(1:min(n,length(yProcessed))),'Color',[0.82 0.34 0.16],'LineWidth',0.8);
        hold(axTime,'off');
        title(axTime,'Time Domain: Input and Processed Signal');
        xlabel(axTime,'Time (seconds)'); ylabel(axTime,'Amplitude');
        legend(axTime,{'Input','Processed'},'Location','northeast'); grid(axTime,'on');

        N = min(length(xCurrent),max(1024,2^nextpow2(min(length(xCurrent),8*Fs))));
        a = oneSidedFFT(xCurrent(1:N),Fs);
        b = oneSidedFFT(yProcessed(1:min(N,length(yProcessed))),Fs);
        cla(axFFT);
        plot(axFFT,a.f,a.db,'Color',[0.15 0.43 0.68],'LineWidth',0.8); hold(axFFT,'on');
        plot(axFFT,b.f,b.db,'Color',[0.82 0.34 0.16],'LineWidth',0.8);
        hold(axFFT,'off');
        title(axFFT,'Frequency Domain: FFT Magnitude Spectrum');
        xlabel(axFFT,'Frequency (Hz)'); ylabel(axFFT,'Magnitude (dB)');
        xlim(axFFT,[0 Fs/2]); legend(axFFT,{'Input','Processed'},'Location','northeast');
        grid(axFFT,'on');
        drawnow;
    end

    function out = oneSidedFFT(x,fs)
        x = x(:);
        N = length(x);
        if N < 2, N=2; x=[x; zeros(N-length(x),1)]; end
        w = 0.5-0.5*cos(2*pi*(0:N-1)'/(N-1));
        X = fft(x.*w);
        K = floor(N/2)+1;
        mag = abs(X(1:K))/sum(w);
        if K > 2, mag(2:end-1)=2*mag(2:end-1); end
        out.f = (0:K-1)'*fs/N;
        out.db = 20*log10(mag+1e-12);
    end

    % ==================== Butterworth LPF ====================
    function applyLowpass(~,~)
        if ~hasAudio(), return; end
        fc = str2double(get(cutoffEdit,'String'));
        order = str2double(get(orderEdit,'String'));
        if ~isfinite(fc) || fc <= 0 || fc >= Fs/2 || ...
                ~isfinite(order) || order < 1 || order > 10 || fix(order) ~= order
            errordlg('Cutoff must be between 0 and Fs/2. Filter order must be an integer from 1 to 10.','Filter Parameters');
            return;
        end
        try
            if exist('butter','file') ~= 2
                error('The butter function was not found. Install/enable MATLAB Signal Processing Toolbox.');
            end
            [b,a] = butter(order,fc/(Fs/2),'low');
            if exist('filtfilt','file') == 2
                yProcessed = filtfilt(b,a,xCurrent);
                method = 'zero-phase forward/backward filtering';
            else
                yProcessed = filter(b,a,xCurrent);
                method = 'causal filtering';
            end
            yProcessed = yProcessed(:);
            setStatus('Butterworth low-pass filter applied');
            updatePlots();
            setResult(sprintf('Butterworth LPF: order = %d, cutoff = %.1f Hz, Nyquist = %.1f Hz. Used %s.', ...
                order,fc,Fs/2,method));
        catch ME
            errordlg(ME.message,'Butterworth Filter Error');
        end
    end

    % ==================== Denoising ====================
    function applyDenoising(~,~)
        if ~hasAudio(), return; end
        method = get(denoisePopup,'Value');
        try
            if method == 1
                yProcessed = spectralSubtraction(xCurrent,Fs);
                label = 'Spectral subtraction applied';
                explanation = 'STFT frames are used to estimate the noise spectrum from quiet frames, subtract it from the noisy magnitude spectrum, and reconstruct the signal.';
            else
                M = 5;
                h = ones(M,1)/M;
                yProcessed = conv(xCurrent,h,'same');
                label = 'Moving average applied';
                explanation = 'A 5-point moving-average FIR filter smooths the signal. It reduces random variation but can also attenuate sharp changes.';
            end
            setStatus(label);
            updatePlots();
            setResult(explanation);
        catch ME
            errordlg(ME.message,'Noise Reduction Error');
        end
    end

    function y = spectralSubtraction(x,fs)
        % STFT-style spectral subtraction implemented with FFT and overlap-add.
        x = x(:);
        frameLen = 1024;
        if length(x) < frameLen
            frameLen = 2^floor(log2(max(64,length(x))));
        end
        frameLen = max(64,frameLen);
        hop = floor(frameLen/4);
        win = 0.5-0.5*cos(2*pi*(0:frameLen-1)'/(frameLen-1));
        padded = [zeros(frameLen,1); x; zeros(frameLen,1)];
        nFrames = 1+floor((length(padded)-frameLen)/hop);
        spec = zeros(frameLen,nFrames);
        energy = zeros(1,nFrames);
        for q=1:nFrames
            idx=(q-1)*hop+(1:frameLen);
            z=padded(idx).*win;
            spec(:,q)=fft(z);
            energy(q)=mean(abs(spec(:,q)));
        end
        [~,orderIdx]=sort(energy,'ascend');
        nQuiet=max(1,ceil(0.20*nFrames));
        noiseMag=mean(abs(spec(:,orderIdx(1:nQuiet))),2);
        enhanced=zeros(size(spec));
        alpha=1.5; % subtraction factor, adjustable in source for experimentation
        floorGain=0.08;
        for q=1:nFrames
            mag=abs(spec(:,q));
            phase=angle(spec(:,q));
            cleanMag=max(mag-alpha*noiseMag,floorGain*mag);
            enhanced(:,q)=cleanMag.*exp(1i*phase);
        end
        ypad=zeros(size(padded));
        weight=zeros(size(padded));
        for q=1:nFrames
            idx=(q-1)*hop+(1:frameLen);
            frame=real(ifft(enhanced(:,q))).*win;
            ypad(idx)=ypad(idx)+frame;
            weight(idx)=weight(idx)+win.^2;
        end
        valid=weight>1e-8;
        ypad(valid)=ypad(valid)./weight(valid);
        ypad(~valid)=0;
        y=ypad(frameLen+(1:length(x)));
        y=y(:);
    end

    % ==================== SNR ====================
    function calculateSNR(~,~)
        if isempty(xClean) || isempty(xCurrent) || isempty(yProcessed)
            setResult('SNR unavailable: load or record audio first.');
            return;
        end
        if length(xClean) ~= length(xCurrent) || ...
                norm(xCurrent-xClean) < 1e-10
            setResult('No known added-noise reference is available. Use Add Test Noise to create a clean reference and calculate valid SNR.');
            return;
        end
        before = snrValue(xClean,xCurrent);
        after = snrValue(xClean,yProcessed);
        setResult(sprintf('Measured against retained clean reference: SNR before = %.2f dB; SNR after = %.2f dB; change = %.2f dB.', ...
            before,after,after-before));
    end

    function v = snrValue(clean,noisy)
        clean=clean(:); noisy=noisy(:);
        n=min(length(clean),length(noisy));
        clean=clean(1:n); noisy=noisy(1:n);
        noise=noisy-clean;
        v=10*log10((mean(clean.^2)+eps)/(mean(noise.^2)+eps));
    end

    % ==================== LTI and convolution ====================
    function ltiDemo(~,~)
        % Lecture-aligned FIR example: h[n] = [0.5 0.25], y[n] = x[n]*h[n].
        x = [1 2 1 0 0];
        h = [0.5 0.25];
        y = conv(x,h);
        d = figure('Name','LTI System and Digital Convolution', ...
            'Color','w','Position',[220 180 950 570]);
        subplot(3,1,1); stem(0:length(x)-1,x,'filled');
        title('Input sequence x[n]'); xlabel('n'); ylabel('Amplitude'); grid on;
        subplot(3,1,2); stem(0:length(h)-1,h,'filled');
        title('Impulse response h[n]'); xlabel('n'); ylabel('Amplitude'); grid on;
        subplot(3,1,3); stem(0:length(y)-1,y,'filled');
        title('Output y[n] = x[n] * h[n] (linear convolution)'); xlabel('n'); ylabel('Amplitude'); grid on;
        setResult('LTI demonstration: impulse response h[n] = [0.5, 0.25]. Output is obtained using the convolution sum y[n] = x[n] * h[n].');
    end

    % ==================== Playback / export / reset ====================
    function playInput(~,~)
        if isempty(xCurrent), warndlg('Load or record audio first.'); return; end
        playSignal(xCurrent);
    end

    function playOutput(~,~)
        if isempty(yProcessed), warndlg('No processed signal available.'); return; end
        playSignal(yProcessed);
    end

    function playSignal(x)
        try
            stopPlayer();
            audioPlayer = audioplayer(x,Fs);
            play(audioPlayer);
        catch ME
            errordlg(ME.message,'Playback Error');
        end
    end

    function saveOutput(~,~)
        if isempty(yProcessed), warndlg('No processed output to save.'); return; end
        [file,path] = uiputfile('processed_voice.wav','Save processed audio');
        if isequal(file,0), return; end
        try
            audiowrite(fullfile(path,file),yProcessed,Fs);
            msgbox('Processed WAV file saved successfully.','Export');
        catch ME
            errordlg(ME.message,'Save Error');
        end
    end

    function resetSignal(~,~)
        if isempty(xCurrent), return; end
        yProcessed=xCurrent;
        setStatus('Processed signal reset to input');
        updatePlots();
        setResult('Processed output has been reset to the current input signal.');
    end

    function updateSamplingLabels()
        set(fsValue,'String',sprintf('%.0f Hz',Fs));
        set(nyqValue,'String',sprintf('%.0f Hz',Fs/2));
    end

    function setStatus(extra)
        if nargin<1, extra=''; end
        if isempty(xCurrent)
            s='No audio loaded';
        else
            s=sprintf('%s | Fs: %.0f Hz | Duration: %.2f s',audioName,Fs,length(xCurrent)/Fs);
        end
        if ~isempty(extra), s=[s ' | ' extra]; end
        set(status,'String',s);
    end

    function setResult(s)
        set(resultText,'String',s);
    end

    function y = normalizeAudio(a)
        y=a(:);
        p=max(abs(y));
        if p>0.999, y=0.999*y/p; end
    end

    function stopPlayer()
        if ~isempty(audioPlayer)
            try, stop(audioPlayer); catch, end
        end
    end

    function closeApp(~,~)
        stopPlayer();
        delete(fig);
    end
end
