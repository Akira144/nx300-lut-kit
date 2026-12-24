using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.IO;
using System.Text;
using System.Windows.Forms;

namespace NyLutTool
{
    internal static class Program
    {
        private static readonly string[] DefaultKeys = new string[]
        {
            "nx-original-sunlight",
            "nx-original-clearblue",
            "nx-original-softcolor",
            "nx-original-coolnight",
            "nx300-hard-mono",
            "nx300-adjust-base"
        };

        private static bool IsDefault(string name)
        {
            for (int i = 0; i < DefaultKeys.Length; i++)
                if (string.Equals(name, DefaultKeys[i], StringComparison.OrdinalIgnoreCase)) return true;
            return false;
        }

        [STAThread]
        private static int Main(string[] args)
        {
            if (args.Length == 0 || (args.Length == 1 && args[0] == "--gui"))
            {
                Application.EnableVisualStyles();
                Application.SetCompatibleTextRenderingDefault(false);
                string baseDir = Path.GetFullPath(Path.Combine(AppDomain.CurrentDomain.BaseDirectory, ".."));
                Application.Run(new MainForm(Path.Combine(baseDir, "LUT-IN"), Path.Combine(baseDir, "nx300m-mod")));
                return 0;
            }

            string input = null;
            string modRoot = null;
            bool replace = false;
            bool noBackup = false;
            for (int i = 0; i < args.Length; i++)
            {
                if (args[i] == "--import" && i + 1 < args.Length) input = args[++i];
                else if (args[i] == "--mod-root" && i + 1 < args.Length) modRoot = args[++i];
                else if (args[i] == "--replace") replace = true;
                else if (args[i] == "--no-backup") noBackup = true;
            }
            if (input == null || modRoot == null)
            {
                Console.Error.WriteLine("Usage: NyLutTool.exe --import LUT-DIR --mod-root nx300m-mod [--replace] [--no-backup]");
                return 2;
            }
            return RunBatch(input, modRoot, replace, noBackup, delegate(string s) { Console.WriteLine(s); });
        }

        private static int RunBatch(string input, string modRoot, bool replace, bool noBackup, Action<string> log)
        {
            if (!Directory.Exists(input))
            {
                log("ERROR: input folder not found: " + input);
                return 2;
            }
            string[] files = Directory.GetFiles(input, "*.cube", SearchOption.AllDirectories);
            if (files.Length == 0)
            {
                log("ERROR: no .cube under " + input);
                return 2;
            }
            Array.Sort(files, StringComparer.OrdinalIgnoreCase);
            string looks = Path.Combine(modRoot, "looks");

            if (replace)
            {
                string backup = ReplaceLooks(modRoot, noBackup);
                if (backup != null) log("REPLACE old looks -> " + backup);
                else log("REPLACE old looks removed (no backup)");
            }
            if (!Directory.Exists(looks)) Directory.CreateDirectory(looks);

            HashSet<string> existing = ExistingKeys(modRoot);
            HashSet<string> used = new HashSet<string>(existing, StringComparer.OrdinalIgnoreCase);
            int ok = 0, skipped = 0, failed = 0;
            foreach (string file in files)
            {
                string stem = Path.GetFileNameWithoutExtension(file);
                string baseKey = SanitizeKey(stem);
                if (!replace && existing.Contains(baseKey))
                {
                    log("SKIP " + Path.GetFileName(file) + ": key already in looks.txt: " + baseKey);
                    skipped++;
                    continue;
                }
                string key = UniqueKey(baseKey, used);
                string label = stem.Trim();
                if (label.Length == 0) label = key;
                label = label.Replace("|", "-");
                try
                {
                    Cube cube = LoadCube(file);
                    byte[] data = ConvertCube(cube);
                    string tableDir = Path.Combine(looks, key);
                    Directory.CreateDirectory(tableDir);
                    File.WriteAllBytes(Path.Combine(tableDir, "table.d4lut"), data);
                    WriteCatalogue(modRoot, key, label, !noBackup);
                    log("OK  " + Path.GetFileName(file) + " -> " + key + " (" + data.Length + " B)");
                    log("    " + key + "|" + label + "|0|0|0|0|0|0|0");
                    ok++;
                }
                catch (Exception ex)
                {
                    log("FAIL " + Path.GetFileName(file) + ": " + ex.Message);
                    failed++;
                }
            }
            log("done: ok=" + ok + " skipped=" + skipped + " failed=" + failed + " -> " + modRoot);
            return failed == 0 ? 0 : 1;
        }

        private static string ReplaceLooks(string modRoot, bool noBackup)
        {
            string looks = Path.Combine(modRoot, "looks");
            string cataloguePath = Path.Combine(modRoot, "looks.txt");
            string stamp = DateTime.Now.ToString("yyyyMMdd-HHmmss");
            string backup = null;
            List<string> defaultLines = new List<string>();
            if (File.Exists(cataloguePath))
            {
                string[] lines = File.ReadAllLines(cataloguePath, Encoding.UTF8);
                foreach (string line in lines)
                {
                    if (line.IndexOf('|') < 0) continue;
                    string key = line.Split('|')[0].Trim();
                    if (IsDefault(key)) defaultLines.Add(line);
                }
            }

            if (Directory.Exists(looks))
            {
                if (!noBackup)
                {
                    backup = Path.Combine(modRoot, "looks.old-" + stamp);
                    Directory.Move(looks, backup);
                }
                else
                {
                    foreach (string dir in Directory.GetDirectories(looks))
                    {
                        if (IsDefault(Path.GetFileName(dir))) continue;
                        Directory.Delete(dir, true);
                    }
                    foreach (string file in Directory.GetFiles(looks))
                        File.Delete(file);
                }
            }

            Directory.CreateDirectory(looks);
            if (backup != null)
            {
                foreach (string d in Directory.GetDirectories(backup))
                {
                    string name = Path.GetFileName(d);
                    if (!IsDefault(name)) continue;
                    string dst = Path.Combine(looks, name);
                    if (!Directory.Exists(dst)) CopyDirectory(d, dst);
                }
            }

            if (File.Exists(cataloguePath))
            {
                if (!noBackup) File.Copy(cataloguePath, Path.Combine(modRoot, "looks.txt.bak"), true);
                else
                {
                    string bak = Path.Combine(modRoot, "looks.txt.bak");
                    if (File.Exists(bak)) File.Delete(bak);
                }
            }
            StringBuilder sb = new StringBuilder();
            foreach (string line in defaultLines) sb.Append(line).Append('\n');
            File.WriteAllText(cataloguePath, sb.ToString(), new UTF8Encoding(false));

            string state = Path.Combine(modRoot, ".state");
            if (Directory.Exists(state))
            {
                string stateBackup = backup == null ? null : Path.Combine(modRoot, "state.old-" + stamp);
                if (stateBackup != null) Directory.CreateDirectory(stateBackup);
                foreach (string path in Directory.GetFileSystemEntries(state))
                {
                    string name = Path.GetFileName(path);
                    if (!(name.StartsWith("lut-choice") || name.StartsWith("lut-favorites") || name.StartsWith("lut-preset-")))
                        continue;
                    if (stateBackup != null) Directory.Move(path, Path.Combine(stateBackup, name));
                    else if (Directory.Exists(path)) Directory.Delete(path, true);
                    else File.Delete(path);
                }
            }
            return backup;
        }

        private static void CopyDirectory(string src, string dst)
        {
            Directory.CreateDirectory(dst);
            foreach (string file in Directory.GetFiles(src))
                File.Copy(file, Path.Combine(dst, Path.GetFileName(file)), true);
            foreach (string dir in Directory.GetDirectories(src))
                CopyDirectory(dir, Path.Combine(dst, Path.GetFileName(dir)));
        }

        private static HashSet<string> ExistingKeys(string modRoot)
        {
            HashSet<string> set = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            string path = Path.Combine(modRoot, "looks.txt");
            if (!File.Exists(path)) return set;
            foreach (string line in File.ReadAllLines(path, Encoding.UTF8))
            {
                if (line.IndexOf('|') < 0) continue;
                string key = line.Split('|')[0].Trim();
                if (key.Length > 0) set.Add(key);
            }
            return set;
        }

        private static string SanitizeKey(string name)
        {
            StringBuilder sb = new StringBuilder();
            bool lastDash = false;
            string lower = name.ToLowerInvariant();
            foreach (char ch in lower)
            {
                bool ok = (ch >= 'a' && ch <= 'z') || (ch >= '0' && ch <= '9') || ch == '_' || ch == '-';
                if (ok) { sb.Append(ch); lastDash = (ch == '-'); }
                else if (!lastDash) { sb.Append('-'); lastDash = true; }
            }
            string s = sb.ToString().Trim('-');
            if (s.Length > 40) s = s.Substring(0, 40).Trim('-');
            return s.Length == 0 ? "new-lut" : s;
        }

        private static string UniqueKey(string baseKey, HashSet<string> used)
        {
            string key = baseKey;
            int n = 2;
            while (used.Contains(key))
            {
                string suffix = "-" + n.ToString(CultureInfo.InvariantCulture);
                int max = 40 - suffix.Length;
                string stem = baseKey.Length > max ? baseKey.Substring(0, max) : baseKey;
                key = stem + suffix;
                n++;
            }
            used.Add(key);
            return key;
        }

        private static void WriteCatalogue(string modRoot, string key, string label, bool backup)
        {
            string path = Path.Combine(modRoot, "looks.txt");
            string old = File.Exists(path) ? File.ReadAllText(path, Encoding.UTF8) : "";
            foreach (string line in old.Split(new string[] { "\r\n", "\n" }, StringSplitOptions.None))
            {
                if (line.IndexOf('|') < 0) continue;
                if (string.Equals(line.Split('|')[0].Trim(), key, StringComparison.OrdinalIgnoreCase))
                    throw new Exception("looks.txt already contains key: " + key);
            }
            if (old.Length > 0 && !old.EndsWith("\n")) old += "\n";
            if (backup && File.Exists(path)) File.Copy(path, Path.Combine(modRoot, "looks.txt.bak"), true);
            File.WriteAllText(path, old + key + "|" + label + "|0|0|0|0|0|0|0\n", new UTF8Encoding(false));
        }

        private class Cube
        {
            public int Size;
            public double[] Low = new double[] { 0, 0, 0 };
            public double[] High = new double[] { 1, 1, 1 };
            public double[][] Values;
        }

        private static Cube LoadCube(string path)
        {
            Cube c = new Cube();
            List<double[]> values = new List<double[]>();
            bool sawSize = false;
            foreach (string raw in File.ReadAllLines(path, Encoding.UTF8))
            {
                string line = raw.Trim();
                int hash = line.IndexOf('#');
                if (hash >= 0) line = line.Substring(0, hash).Trim();
                if (line.Length == 0) continue;
                string[] tok = line.Split(new char[] { ' ', '\t' }, StringSplitOptions.RemoveEmptyEntries);
                if (tok.Length == 0) continue;
                string head = tok[0].ToUpperInvariant();
                if (head == "TITLE") continue;
                if (head == "LUT_1D_SIZE" || head == "LUT_1D_INPUT_RANGE")
                    throw new Exception("1D shaper LUT is not supported; export a 3D .cube");
                if (head == "LUT_3D_SIZE")
                {
                    if (sawSize || tok.Length != 2) throw new Exception("duplicate/invalid LUT_3D_SIZE");
                    c.Size = int.Parse(tok[1], CultureInfo.InvariantCulture);
                    if (c.Size < 2 || c.Size > 129) throw new Exception("LUT_3D_SIZE must be 2..129");
                    sawSize = true;
                    continue;
                }
                if (head == "DOMAIN_MIN" || head == "DOMAIN_MAX")
                {
                    if (tok.Length != 4) throw new Exception("invalid domain");
                    double[] d = new double[3];
                    for (int i = 0; i < 3; i++) d[i] = double.Parse(tok[i + 1], CultureInfo.InvariantCulture);
                    if (head == "DOMAIN_MIN") c.Low = d; else c.High = d;
                    continue;
                }
                if (!sawSize) throw new Exception("missing LUT_3D_SIZE");
                if (tok.Length < 3) throw new Exception("invalid cube row");
                double[] v = new double[3];
                for (int i = 0; i < 3; i++) v[i] = double.Parse(tok[i], CultureInfo.InvariantCulture);
                values.Add(v);
            }
            if (!sawSize) throw new Exception("missing LUT_3D_SIZE");
            int expected = c.Size * c.Size * c.Size;
            if (values.Count != expected)
                throw new Exception("incomplete cube: " + values.Count + " rows, expected " + expected);
            c.Values = values.ToArray();
            return c;
        }

        private static byte[] ConvertCube(Cube c)
        {
            byte[] data = new byte[4380];
            int offset = 0;
            for (int plane = 0; plane < 3; plane++)
            {
                for (int r = 0; r < 9; r++)
                {
                    for (int g = 0; g < 9; g++)
                    {
                        for (int b = 0; b < 9; b++)
                        {
                            double[] rgb = Sample(c, r / 8.0, g / 8.0, b / 8.0);
                            double x = rgb[plane];
                            if (x < 0) x = 0; if (x > 1) x = 1;
                            int word = (int)Math.Floor(x * 1023.0 + 1e-9);
                            data[offset++] = (byte)(word & 255);
                            data[offset++] = (byte)((word >> 8) & 255);
                        }
                    }
                }
                data[offset++] = 0;
                data[offset++] = 0;
            }
            return data;
        }

        private static double[] Sample(Cube c, double r, double g, double b)
        {
            double[] coords = new double[] { r, g, b };
            int[] i0 = new int[3];
            double[] f = new double[3];
            for (int k = 0; k < 3; k++)
            {
                double t = (coords[k] - c.Low[k]) / (c.High[k] - c.Low[k]);
                if (t < 0) t = 0; if (t > 1) t = 1;
                double x = t * (c.Size - 1);
                int i = (int)Math.Floor(x);
                if (i > c.Size - 2) i = c.Size - 2;
                i0[k] = i;
                f[k] = x - i;
            }
            double[] outv = new double[] { 0, 0, 0 };
            for (int db = 0; db <= 1; db++)
                for (int dg = 0; dg <= 1; dg++)
                    for (int dr = 0; dr <= 1; dr++)
                    {
                        int index = ((i0[2] + db) * c.Size + (i0[1] + dg)) * c.Size + (i0[0] + dr);
                        double w = (dr == 1 ? f[0] : 1 - f[0]) * (dg == 1 ? f[1] : 1 - f[1]) * (db == 1 ? f[2] : 1 - f[2]);
                        double[] v = c.Values[index];
                        outv[0] += v[0] * w;
                        outv[1] += v[1] * w;
                        outv[2] += v[2] * w;
                    }
            return outv;
        }

        private class MainForm : Form
        {
            private TextBox lutBox;
            private TextBox modBox;
            private TextBox logBox;

            public MainForm(string defaultLut, string defaultMod)
            {
                Text = "NX300 LUT Import";
                Width = 700; Height = 430;
                StartPosition = FormStartPosition.CenterScreen;
                FormBorderStyle = FormBorderStyle.FixedDialog;
                MaximizeBox = false;

                Label l1 = new Label(); l1.Text = "LUT folder"; l1.Left = 12; l1.Top = 14; l1.Width = 90;
                lutBox = new TextBox(); lutBox.Left = 110; lutBox.Top = 10; lutBox.Width = 450; lutBox.Text = defaultLut;
                Button b1 = new Button(); b1.Text = "..."; b1.Left = 570; b1.Top = 8; b1.Width = 40;
                b1.Click += delegate { ChooseFolder(lutBox); };

                Label l2 = new Label(); l2.Text = "nx300m-mod"; l2.Left = 12; l2.Top = 50; l2.Width = 90;
                modBox = new TextBox(); modBox.Left = 110; modBox.Top = 46; modBox.Width = 450; modBox.Text = defaultMod;
                Button b2 = new Button(); b2.Text = "..."; b2.Left = 570; b2.Top = 44; b2.Width = 40;
                b2.Click += delegate { ChooseFolder(modBox); };

                Button run = new Button(); run.Text = "Import (replace, keep defaults)"; run.Left = 110; run.Top = 82; run.Width = 240;
                run.Click += delegate
                {
                    logBox.Text = "";
                    int rc = RunBatch(lutBox.Text, modBox.Text, true, true, delegate(string s) { logBox.AppendText(s + "\r\n"); });
                    if (rc == 0) MessageBox.Show("Import complete.", "NX300 LUT Import");
                    else MessageBox.Show("Import failed; see log.", "NX300 LUT Import", MessageBoxButtons.OK, MessageBoxIcon.Error);
                };

                logBox = new TextBox();
                logBox.Left = 12; logBox.Top = 122; logBox.Width = 660; logBox.Height = 250;
                logBox.Multiline = true; logBox.ScrollBars = ScrollBars.Vertical; logBox.ReadOnly = true;

                Controls.Add(l1); Controls.Add(lutBox); Controls.Add(b1);
                Controls.Add(l2); Controls.Add(modBox); Controls.Add(b2);
                Controls.Add(run); Controls.Add(logBox);
            }

            private void ChooseFolder(TextBox box)
            {
                FolderBrowserDialog d = new FolderBrowserDialog();
                d.SelectedPath = box.Text;
                if (d.ShowDialog() == DialogResult.OK) box.Text = d.SelectedPath;
            }
        }
    }
}
