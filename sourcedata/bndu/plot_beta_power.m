
BETA     = [20, 30];  % 20-30Hz

WIDTH  = 0.5*4; % in seconds, length of the window to plot
OFFSET = 0.5;   % start the window 0.6 before the heel strike

NUM_REC = 13; % number of recordings

beta_avg = [];

for i = 1:NUM_REC
    
    load(sprintf('P%i_step_sitting.mat', i));
    fprintf('Processing P%i...\n', i)
    
    for hs = 1:2  % left and right hemisphere
        fnames = fieldnames(Data.LFP);
        if hs == 1
            tmp = strfind(fnames, 'L');
        elseif hs == 2
            tmp = strfind(fnames, 'R');
        end
        idx = find(not(cellfun('isempty',tmp)));
        idx(idx == find(strcmp(fnames, 'samplingRate'))) = [];
        
        channels = fnames(idx);
        if isempty(channels)
            channels = {'X'};  % relevant for i == 10, where the right electrodes were 
            % not analysed because they were contaminated too heavily by artefacts
        end
        
        rel_beta = [];
        for c = 1:numel(channels)
            currChan = channels{c};
            % currChan = Data.besthsnels{hs}; % alternative, if you only
            % want to look at the best hsnel

            if strcmp(currChan, 'X')
                rel_beta = nan(size(trial_avg));
                continue
            end

            LFP = Data.LFP.(currChan);
            SR  = Data.LFP.samplingRate;

            flt_data  = ft_preproc_highpassfilter(LFP, SR, BETA(1), 4, 'but', 'twopass'); % twopass
            beta_flt  = ft_preproc_lowpassfilter(flt_data, SR, BETA(2), 4, 'but', 'twopass'); % twopass
            beta_pow  = abs(hilbert(beta_flt)).^2;  

            beta_pow  = smooth(beta_pow, 0.2*SR)';

            isRight   = Data.evts.steps.right;
            outliers  = Data.evts.steps.outlier;

            % align all data to the right heel strike
            currSteps = Data.evts.steps.times( isRight & ~outliers);

            trialsMatrix = getTrialsMatrix(currSteps, beta_pow, 1/SR, WIDTH, OFFSET);

            % Compute relative power [%]
            trial_avg = mean(trialsMatrix,2);
            rel_beta(:,c) = (trial_avg - mean(trial_avg)) / mean(trial_avg) * 100;
        end
        
        % average across all channels of one hemisphere
        beta_avg(i, hs, :) = mean(rel_beta, 2);
       
    end
end


%% Plot the average beta power

fig_h = figure;
subplot(2,1,1)
for hs = 1:2
    subj_avg = squeeze(nanmean(beta_avg(:, hs, :)));
    plot(subj_avg, 'LineWidth', 2); hold on    
end

legend({'Left STN', 'Right STN'})
yLims = get(gca, 'YLim');
% Plot the triggers (note though, that data is only aligned to the right 
% heelstrike)
plot(OFFSET*SR * [1,1], yLims, '--', 'Color', 'k')
plot(OFFSET*3*SR * [1,1], yLims, '--', 'Color', 'k')
ylabel(sprintf('%i-%i Hz power [%%]', BETA))

xTicks = [OFFSET-0.5, OFFSET, OFFSET+0.5, OFFSET+1]*SR;
xTicks(1) = 1;
set(gca, 'XTick', xTicks)           
xTickLabeling = {'-.5', '0', '.5', '     1 [s]'};
set(gca, 'XTickLabel', xTickLabeling); 
xlabel('0s = Right heelstrike,     1s = Left heelstrike')
yLims = get(gca, 'YLim');
axis([1, numel(subj_avg), yLims])


