"""Normalize the local Administrator SDDL alias using Windows' own SID parser."""

# This source is appended only to the separately verified shared winfs.py.
import re as _local_admin_re

_original_sddl_of_handle = sddl_of_handle


@functools.lru_cache(maxsize=1)
def _local_administrator_sid():
    descriptor = ctypes.c_void_p()
    owner = ctypes.c_void_p()
    defaulted = wintypes.BOOL()
    _a32.GetSecurityDescriptorOwner.argtypes = [
        ctypes.c_void_p,
        ctypes.POINTER(ctypes.c_void_p),
        ctypes.POINTER(wintypes.BOOL),
    ]
    _a32.GetSecurityDescriptorOwner.restype = wintypes.BOOL
    if not _a32.ConvertStringSecurityDescriptorToSecurityDescriptorW(
        "O:LA", 1, ctypes.byref(descriptor), None
    ):
        raise _fail()
    try:
        if (
            not _a32.GetSecurityDescriptorOwner(
                descriptor, ctypes.byref(owner), ctypes.byref(defaulted)
            )
            or not owner.value
        ):
            raise _fail()
        return _string_sid(owner)
    finally:
        _k32.LocalFree(descriptor)


def sddl_of_handle(handle):
    text = _original_sddl_of_handle(handle)
    if "O:LA" not in text and ";LA)" not in text:
        return text
    return _local_admin_re.sub(
        r"(?<=O:)LA(?=G:|D:|S:|$)|(?<=;)LA(?=\))",
        lambda _: _local_administrator_sid(),
        text,
    )
