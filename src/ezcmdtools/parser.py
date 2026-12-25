from __future__ import annotations
from .exceptions import IdentifierCollisionException, InvalidExpecteeTypeException, CollidingFlagNamesException, CollidingKeyedValueNamesException, CollidingGateNamesException, UnexpectedValuesException, NotEnoughArgumentsToReadKeyedValueException, InvalidStateException
from .policies import FlagDuplicationPolicy, KeyedValueDuplicationPolicy, GateDuplicationPolicy, TypeErrorReportingPolicy, CountErrorReportingPolicy
from .groups import Value, Flag, KeyedValue, Gate
from . import argument_types, gate_sizes
from .condition import Condition
from .helper import Helper
from typing import Callable


class Parser:
    def __init__(self, description: str = "This application does the apping vro", informer: Callable[..., None] = None) -> None:
        """
        Me wen parser do the parsing :)
        NOTE: description for the parser is expected to be just a description of what your program is and maybe some examples (the usage), individual `groups` also have their own descriptions
        """
        self.description = description

        if informer is not None:
            self._inform = informer
        
        self._helper: Helper = Helper()
        self._helper._parser = self
        
        self.set_flavour()
        self.set_rules()
        self.set_policies()

        self._expected_values: list[Value] = []
        self._expected_flags: list[Flag] = []
        self._expected_keyed_values: list[KeyedValue] = []
        self._expected_gates: list[Gate] = []

        self.unexpected_values: list[str] = []
        self.unexpected_flags: list[str] = []
        self.unexpected_gates: list[str] = []
        self.unexpected_keyed_values: list[str] = []
        
        self._flag_map: dict[str, Flag] = {} # Maps the flag name (Each may have many different names)
        self._gate_map: dict[str, Gate] = {} # Maps the gate name (Each may have many different names)
        self._keyed_value_map: dict[str, KeyedValue] = {} # Maps the keyed_value name (Each may have many different names)

        self._invalidators: list[tuple[Condition, str]] = []
        '''List of tuples of invalidation conditions and the reason why they are invalid'''
        self._informers: list[tuple[Condition, str]] = []
        '''List of tuples of conditions and information that is printed if the condition is true'''

        self._reason_for_abort: Exception = None
        '''
        Stores the reason (an exception) why parsing was unsuccessful
        NOTE: If this is remains None, parsing was successful
        '''

    def set_flavour(
            self,
            gate_identifier: str = "--",
            flag_identifier: str = "-",
            keyed_value_identifier: str = "$",
    ):
        """
        NOTE: The identifiers provided must follow the following order of descriptivity `Gate > KeyedValue > Flag` (Since that is the order in which we check what an argument is)
        """
        self._gate_identifier = gate_identifier
        self._keyed_value_identifier = keyed_value_identifier
        self._flag_identifier = flag_identifier

        if self._flag_identifier.startswith(self._gate_identifier) or self._keyed_value_identifier.startswith(self._gate_identifier) or self._keyed_value_identifier.startswith(self._flag_identifier):
            raise IdentifierCollisionException()

        return self

    def set_rules(
            self,
            ignore_first_argument: bool = True,
            suppress_warnings: bool = False,
            suppress_information: bool = False
    ):
        """
        NOTE: Ignore first argument when set to True will basically read the list provided in `Parser.parse` from the 2nd element (1 indexed) onwards
        """ 
        self._ignore_first_argument = ignore_first_argument
        self._suppress_warnings = suppress_warnings
        self._suppress_information = suppress_information

        return self
    
    def set_helper(self, helper: Helper):
        """
        Sets the helper that is to be used to help lmao
        NOTE: When parse is called, the Helper is first asked to determine if it has been called, if so normal parsing is stopped and the helper takes over otherwise parsing goes on as normal
        """
        self._helper = helper
        self._helper._parser = self
        return self
    
    def set_policies(
            self,
            keyed_value_duplicate_policy: KeyedValueDuplicationPolicy = KeyedValueDuplicationPolicy.overwrite_and_warn,
            flag_duplicate_policy: FlagDuplicationPolicy = FlagDuplicationPolicy.ignore_and_warn,
            gate_duplicate_policy: GateDuplicationPolicy = GateDuplicationPolicy.append_and_warn,

            value_type_error_reporting_policy: TypeErrorReportingPolicy = TypeErrorReportingPolicy.ignore_and_warn,
            keyed_value_type_error_reporting_policy: TypeErrorReportingPolicy = TypeErrorReportingPolicy.forbid,
            gate_type_error_reporting_policy: TypeErrorReportingPolicy = TypeErrorReportingPolicy.forbid,

            gate_count_error_reporting_policy: CountErrorReportingPolicy = CountErrorReportingPolicy.forbid,

            excess_arguments_policy: CountErrorReportingPolicy = CountErrorReportingPolicy.ignore_and_warn
    ):
        """
        NOTE: Values don't have a DuplicationPolicy (Since they can never be duplicated)
        NOTE: Flags don't have TypeErrorPolicy or CountErrorReportinPolicy (Since they are just flags vro)
        
        """
        self._default_keyed_value_duplicate_policy = keyed_value_duplicate_policy
        self._default_flag_duplicate_policy = flag_duplicate_policy
        self._default_gate_duplicate_policy = gate_duplicate_policy
        self._default_value_type_reporting_policy = value_type_error_reporting_policy
        self._default_keyed_value_type_error_reporting_policy = keyed_value_type_error_reporting_policy
        self._default_gate_type_error_reporting_policy = gate_type_error_reporting_policy
        self._default_gate_count_error_reporting_policy = gate_count_error_reporting_policy

        self._excess_arguments_policy = excess_arguments_policy

        return self

    def expect(
            self,
            *expectees: (Value | Flag | KeyedValue | Gate),
            reset = True
    ):
        """
        Provide the Values, Flags, KeyedValues and Gates that are to be handled
        NOTE: Resets all the expectees if `reset` is set to True
        """
        for expectee in expectees:
            if reset:
                expectee.reset()
            if isinstance(expectee, Value):
                self._expected_values.append(expectee)

            elif isinstance(expectee, Flag):
                for name in expectee._names:
                    if self._flag_map.get(name) is not None:
                        raise CollidingFlagNamesException(self._flag_map[name], expectee)
                    
                    self._flag_map[name] = expectee
                self._expected_flags.append(expectee)

            elif isinstance(expectee, KeyedValue):
                for name in expectee._names:
                    if self._keyed_value_map.get(name) is not None:
                        raise CollidingKeyedValueNamesException(self._keyed_value_map[name], expectee)
                    self._keyed_value_map[name] = expectee

                self._expected_keyed_values.append(expectee)

            elif isinstance(expectee, Gate):
                for name in expectee._names:
                    if self._gate_map.get(name) is not None:
                        raise CollidingGateNamesException(self._gate_map[name], expectee)
                    self._gate_map[name] = expectee

                self._expected_gates.append(expectee)

            else:
                raise InvalidExpecteeTypeException(expectee)
        return self
    
    def invalidate(
            self,
            condition: Condition,
            reason: str = "This is invalid because I said so lmao"
    ):
        """
        Provide a condition that checks for invalid states after parsing is completed and the reason why the invalidated state is invalid
        NOTE: The condition is expected to be true if the given state of parsed arguments is invalid
        """
        self._invalidators.append((condition, reason))
        return self
    
    def inform(
            self,
            condition: Condition,
            information: str = "This does nothing"
    ):
        """
        Provide a condition, if it equates to `True`, the `information` is printed out.
        You could use this to inform the user, if for example some option is ignored because another one is set
        """
        self._informers.append((condition, information))
        return self
    
    def _warn(self, *things):
        if not self._suppress_warnings:
            print("WARNING:", *things)
    def _inform(self, *things):
        if not self._suppress_information:
            print("NOTE:", *things)

    def _parse(self, args: list[str]) -> None:
        """Just does purely the parsing part (You probably dont want to use this function, its defined just to make writing the parse function more convenient)"""
        args_length = len(args)

        arg_index = 0
        '''The index of the first argument that has not been resolved yet'''
    
        value_index = 0
        '''The index of the current Value we need to satisfy'''
        max_value_index = len(self._expected_values)

        curr_gate: Gate = None
        '''The current Gate we are parsing'''

        dummy_gate = Gate(argument_types.String, gate_sizes.Atleast(0), (),  duplicate_policy=GateDuplicationPolicy.append, type_error_reporting_policy=TypeErrorReportingPolicy.ignore, count_error_reporting_policy=CountErrorReportingPolicy.ignore, _warner = self._warn)
        '''Just used to make DuplicatePolicy.ignore easier to implement for Gates'''

        jump_back_index = -1
        '''Index to jump back to in case a gate can't be parsed'''  

        rereading_gate = False
        '''This is true when we jump back to read values in case of invalid gates''' 
        
        while arg_index < args_length:
            if args[arg_index].startswith(self._gate_identifier):
                # NOTE: Once we see a gate we ignore all `Values` (forever)
                for value in self._expected_values[value_index:]:value._ignore()
                value_index = max_value_index
                
                gate_name = args[arg_index][len(self._gate_identifier):]
                gate = self._gate_map.get(gate_name)
                if gate is None:
                    self._warn(f"Unexpected gate `{gate_name}`")
                    self.unexpected_gates.append(gate_name)
                    arg_index += 1
                    continue

                if curr_gate is not None:
                    if not curr_gate._finish(self._default_gate_count_error_reporting_policy, self._warn): # finish returns True if it is succesful
                        curr_gate = None
                        rereading_gate = True
                        arg_index = jump_back_index
                        continue
                
                curr_gate = gate
                if not curr_gate._ready(self._default_gate_duplicate_policy, self._warn):
                    curr_gate = dummy_gate

                arg_index += 1
                jump_back_index = arg_index
                rereading_gate = False
                continue
            
            if args[arg_index].startswith(self._keyed_value_identifier):
                keyed_value_name = args[arg_index][len(self._keyed_value_identifier):]
                keyed_value = self._keyed_value_map.get(keyed_value_name)

                if rereading_gate:
                    # NOTE: This may lead to some issues (If we reread a gate and the keyed_value was also set twice and shit)
                    # If a keyed value that we passed is not set, that means not enough values were given to it while reading it
                    arg_index += 2 if keyed_value is not None and keyed_value.is_set else 1
                    continue

                if keyed_value is None:                    
                    self._warn(f"Unexpected KeyedValue `{keyed_value_name}`")
                    self.unexpected_keyed_values.append(keyed_value_name)
                    arg_index += 2
                    continue

                arg_index += 1
                if arg_index >= args_length: # i.e There aren't enough arguments to read
                    raise NotEnoughArgumentsToReadKeyedValueException(keyed_value)
                    
                
                keyed_value._resolve(args[arg_index], self._default_keyed_value_duplicate_policy, self._default_keyed_value_type_error_reporting_policy, self._warn)
                arg_index += 1
                continue

            if args[arg_index].startswith(self._flag_identifier):
                if rereading_gate:
                    arg_index += 1
                    continue

                flag_name = args[arg_index][len(self._flag_identifier):]
                flag = self._flag_map.get(flag_name)
                if flag is None:
                    self._warn(f"Unexpected flag `{flag_name}`")
                    self.unexpected_flags.append(flag_name)
                else:
                    flag._resolve(self._default_flag_duplicate_policy, self._warn)
                
                arg_index += 1
                continue

            
            if curr_gate is not None:
                # If the current gate cannot parse a given arg, then the rest of the args become unexpected arguments (we may still parse other gates and flags)
                if not curr_gate._resolve(args[arg_index], self._default_gate_type_error_reporting_policy, self._warn):
                    curr_gate = None
                    arg_index = jump_back_index
                    rereading_gate = True
                    continue

                arg_index += 1
                continue

            
            if max_value_index <= value_index: # If there are no more Values left to resolve
                if self._excess_arguments_policy != CountErrorReportingPolicy.ignore:
                    self._warn(f"Unexpected argument at position `{arg_index}`, `{args[arg_index]}`")

                self.unexpected_values.append(args[arg_index])
                arg_index += 1
                continue

            # Check if the current Value can successfully parse how much ever it needs to parse
            # NOTE: The Value can raise an Exception if it is required but the arguments couldn't be resolved
            if args_length >= arg_index + self._expected_values[value_index].count and self._expected_values[value_index]._resolve(args[arg_index:arg_index + self._expected_values[value_index].count], self._default_value_type_reporting_policy, self._warn):
                arg_index += self._expected_values[value_index].count
                value_index += 1
                continue

            # The current Value cannot parse the argument, we just ask it to be ignored
            # NOTE: The Value can raise an Exception if it is required
            self._expected_values[value_index]._ignore()
            
            value_index += 1

        if curr_gate is not None: # If the current gate is still open,
            if not curr_gate._finish(self._default_gate_count_error_reporting_policy, self._warn): # Ask it to finish
                curr_gate = None
                rereading_gate = True
                arg_index = jump_back_index
                
                while args_length > arg_index: # If it did not finish, we must jump back
                    # Move the pointer as required
                    if args[arg_index].startswith(self._flag_identifier):
                        arg_index += 1
                        continue

                    # Move the pointer as required
                    if args[arg_index].startswith(self._keyed_value_identifier):
                        keyed_value = self._keyed_value_map.get(args[arg_index][len(self._keyed_value_identifier):])
                        arg_index += 2 if keyed_value is not None and keyed_value.is_set else 1
                        continue                        
                    
                    # We do the whole loop bit just for these set of warning lines
                    if self._excess_arguments_policy != CountErrorReportingPolicy.ignore:
                        self._warn(f"Unexpected argument at position `{arg_index}`, `{args[arg_index]}`!")

                    self.unexpected_values.append(args[arg_index])
                    arg_index += 1

        # In case the argument stream ended before all values were satisfied, we must ignore them
        for value in self._expected_values[value_index:]:value._ignore()
        
        # The reason we don't just put this above (next to where the warning is printed out), is because this will like allow for all the excess arguments to be visible at once
        if self._excess_arguments_policy == CountErrorReportingPolicy.forbid and self.unexpected_values:
            raise UnexpectedValuesException(self.unexpected_values)
        
        
        # Now just check if the state is invalid
        for condition, reason in self._invalidators:
            if condition(self):
                raise InvalidStateException(reason)

        for condition, information in self._informers:
            if condition(self):
                self._inform(information)
    
    def parse(
            self,
            args: list[str] = None
    ) -> tuple[bool, bool, Exception]:
        """
        Parses the list of arguments based on what the user expects
        NOTE: Returns (helper_used?, reason(Exception) if parsing was not successful else None)
        """
        if args is None:
            import sys
            args = sys.argv
            
        if self._ignore_first_argument: args = args[1:]

        if self._helper.needs_to_help(args):
            self._helper.help(args)
            # NOTE: Since the helper never unsuccesfully parses
            return (True, None)
        
        try:
            self._parse(args)
            return (False, None)
        except Exception as e:
            return (False, e)
