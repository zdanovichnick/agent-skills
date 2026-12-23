using System;

namespace Accounts;

public sealed class ResetLink(TimeProvider clock, DateTimeOffset createdAt)
{
    private bool _used;

    public bool TryUse()
    {
        if (_used || clock.GetUtcNow() - createdAt > TimeSpan.FromMinutes(30))
            return false;

        _used = true;
        return true;
    }
}
