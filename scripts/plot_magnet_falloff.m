% Bz vs. distance from a small magnet, compared with 1/r^3
file = 'measurements/2026-12-26-first-sensor-test.csv';

% Read "label" as text, because it mixes names (bg) and distances (30, 40, ...)
opts = detectImportOptions(file);
opts = setvartype(opts, 'label', 'string');
T = readtable(file, opts);

% Background = the last two bg rows (the sensor moved after the first five)
bgRows = find(T.label == "bg");
bg_uT  = mean(T.Bz_uT(bgRows(end-1:end)));

% Distance rows only. "bg", "x", "y", "z" become NaN, so they drop out
r_mm = str2double(T.label);
keep = r_mm >= 30 & r_mm <= 140;
r_mm = r_mm(keep);
B_uT = abs(T.Bz_uT(keep) - bg_uT);

% Error bar: noise of a 64-reading average, plus ~0.1 uT background drift
err_uT = sqrt((T.sdz(keep) / sqrt(64)).^2 + 0.1^2);

% If B = k*r^n, then log(B) = n*log(r) + log(k), so the slope is n
fitPts = r_mm >= 40 & r_mm <= 100;
p = polyfit(log10(r_mm(fitPts)), log10(B_uT(fitPts)), 1);
fprintf('Fitted slope: %.2f (theory: -3)\n', p(1));

% Reference line with the slope fixed at exactly -3
logk  = mean(log10(B_uT(fitPts)) + 3*log10(r_mm(fitPts)));
rLine = logspace(log10(28), log10(150), 100);

fig = figure('Color', 'w');
errorbar(r_mm, B_uT, err_uT, 'o', 'MarkerFaceColor', 'auto');
hold on
plot(rLine, 10^logk * rLine.^(-3), 'r-', 'LineWidth', 1.2);
set(gca, 'XScale', 'log', 'YScale', 'log');
xticks([30 40 50 60 80 100 140]);
xlim([27 155]);
grid on
xlabel('Distance from chip along +X (mm)');
ylabel('|B_z| (\muT)');
legend('Measured (background subtracted)', '1/r^3 line, 40-100 mm');
title(sprintf('First sensor test: fitted slope %.2f (theory -3)', p(1)));

print(fig, 'docs/img/bz-vs-distance.svg', '-dsvg');