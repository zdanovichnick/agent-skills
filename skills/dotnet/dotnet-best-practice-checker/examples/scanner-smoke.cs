// Synthetic source for the search smoke checks. It has no external dependencies.
using System;
using System.Threading;
using System.Threading.Tasks;

internal static class ScannerSmoke
{
    private sealed record Outcome(int Result);

    public static int ReadOutcome() => new Outcome(42).Result; // Domain property, not a Task.

    public static int WaitForResult(Task<int> pending) => pending.Result;

    [Obsolete("Fixture method")]
    public static async Task<
        int> WrappedReadAsync(
        CancellationToken cancellationToken)
    {
        await Task.Delay(10, cancellationToken);
        return 42;
    }

    public static void ForgetCompletion()
    {
        _ = (Task.Delay(10)).ContinueWith(async _ => await Task.Delay(10));
        _ = (WrappedReadAsync(CancellationToken.None));
    }

    public static bool FilteredCatch(bool ignored)
    {
        try { return int.Parse("sample") > 0; }
        catch (FormatException) when (ignored) { /* swallowed */ }
        return false;
    }

    public static int ReadLength(string? value) => value!.Length;

    public static int GuardedLength(string value)
    {
        ArgumentNullException.ThrowIfNull(value);
        return value.Length;
    }
}
