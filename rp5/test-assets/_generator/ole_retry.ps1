# Retry COM calls that Excel rejects while it is busy (RPC_E_CALL_REJECTED): register an OLE message filter.
if (-not ('OleRetryFilter' -as [type])) {
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
[ComImport, Guid("00000016-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IOleMessageFilter {
  [PreserveSig] int HandleInComingCall(int dwCallType, IntPtr hTaskCaller, int dwTickCount, IntPtr lpInterfaceInfo);
  [PreserveSig] int RetryRejectedCall(IntPtr hTaskCallee, int dwTickCount, int dwRejectType);
  [PreserveSig] int MessagePending(IntPtr hTaskCallee, int dwTickCount, int dwPendingType);
}
public class OleRetryFilter : IOleMessageFilter {
  [DllImport("Ole32.dll")] private static extern int CoRegisterMessageFilter(IOleMessageFilter newFilter, out IOleMessageFilter oldFilter);
  public static void Register() { IOleMessageFilter old; CoRegisterMessageFilter(new OleRetryFilter(), out old); }
  public static void Revoke() { IOleMessageFilter old; CoRegisterMessageFilter(null, out old); }
  int IOleMessageFilter.HandleInComingCall(int a, IntPtr b, int c, IntPtr d) { return 0; }
  int IOleMessageFilter.RetryRejectedCall(IntPtr a, int tick, int type) { return (type == 2 && tick < 120000) ? 200 : -1; }
  int IOleMessageFilter.MessagePending(IntPtr a, int b, int c) { return 2; }
}
"@
}
[OleRetryFilter]::Register()
