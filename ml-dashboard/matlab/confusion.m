function confusion(cm, labels, titleStr)
% confusion  Print and plot a confusion matrix.
%
%   confusion(CM, LABELS, TITLESTR) displays the numeric confusion matrix CM
%   (rows = true class, columns = predicted class) and renders a heatmap using
%   base MATLAB graphics only (no toolboxes).

    if nargin < 3, titleStr = 'Confusion Matrix'; end
    if nargin < 2, labels = arrayfun(@(x) sprintf('C%d', x), 1:size(cm,1), 'UniformOutput', false); end

    n = size(cm, 1);

    fprintf('\n%s\n', titleStr);
    fprintf('%10s', '');
    for j = 1:n, fprintf('%10s', char(labels{j})); end
    fprintf('\n');
    for i = 1:n
        fprintf('%10s', char(labels{i}));
        for j = 1:n
            fprintf('%10d', cm(i, j));
        end
        fprintf('\n');
    end

    fig = figure('Name', titleStr, 'NumberTitle', 'off');
    ax = axes('Parent', fig);
    imagesc(cm, 'Parent', ax);
    colormap(ax, 'hot');
    colorbar('Peer', ax);
    ax.XTick = 1:n;
    ax.YTick = 1:n;
    ax.XTickLabel = labels;
    ax.YTickLabel = labels;
    title(ax, titleStr);
    xlabel(ax, 'Predicted');
    ylabel(ax, 'True');
    set(ax, 'YDir', 'normal');
end
